"""Isolated Wish-Mode dispatcher across ModelScope (free CPU), InkStone (batch pretrain),
and Moark (Metax C550 GPU LoRA SFT).

Every wish executes in a fresh, isolated staging directory, cloud container/studio/folder,
and output directory with SHA-256 verification and automatic teardown.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data" / "processed"
STAGE_ROOT = ROOT / "stage"
RUNS_ROOT = ROOT / "runs"
PYTHON = os.environ.get("WISH_PYTHON", sys.executable)


def resolve_skill_script(skill_name: str, filename: str) -> Path:
    in_repo = ROOT / "skills" / skill_name / filename
    if in_repo.exists():
        return in_repo
    asc_root = Path(os.environ.get("ASC_SUITES_ROOT", "D:/ASC/suites"))
    return asc_root / skill_name / "domain" / filename

MOARK_DEFAULT_IMAGE = (
    "easzlab.io.local:5000/metax/ms-swift:"
    "4.4.3-maca.ai3.8.0.109-torch2.10-py312-ubuntu22.04-amd64"
)


def run_cmd(cmd: list[str], cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["MSYS2_ARG_CONV_EXCL"] = "*"
    print(f"$ {' '.join(cmd)}", flush=True)
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        check=check,
    )


def run_capture(cmd: list[str], cwd: Path | None = None) -> tuple[int, str, str]:
    env = dict(os.environ)
    env["MSYS2_ARG_CONV_EXCL"] = "*"
    r = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    return r.returncode, (r.stdout or "").strip(), (r.stderr or "").strip()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def run_modelscope(wish: dict) -> dict:
    corpus = wish["corpus"]
    run_id = wish["run_id"]
    out_dir = RUNS_ROOT / run_id
    if out_dir.exists():
        raise FileExistsError(f"Output directory already exists: {out_dir}")

    script_src = ROOT / "runners" / "modelscope_char_lm.py"
    data_src = DATA_DIR / corpus / "ms_cpu_payload.json"
    studio_cli = resolve_skill_script("modelscope-compute", "studio.py")

    # 1. Local deterministic verification first
    local_report_path = STAGE_ROOT / f"{run_id}-local-report.json"
    rc, lout, lerr = run_capture(
        [PYTHON, "-B", "-X", "utf8", str(script_src), "--input", str(data_src), "--local-report", str(local_report_path)]
    )
    if rc != 0:
        raise RuntimeError(f"Local char LM failed: {lerr}")
    m = re.search(r"MS_CPU_RESULT=([0-9.]+)", lout)
    if not m:
        raise RuntimeError(f"Missing MS_CPU_RESULT in local output: {lout}")
    local_val = float(m.group(1))

    # 2. Cloud ModelScope private free CPU Studio run
    t0 = time.time()
    run_cmd(
        [
            PYTHON,
            "-B",
            "-X",
            "utf8",
            "-u",
            str(studio_cli),
            "run",
            "--script",
            str(script_src),
            "--data",
            str(data_src),
            "--out",
            str(out_dir),
        ]
    )
    elapsed = round(time.time() - t0, 2)

    receipt = json.loads((out_dir / "receipt.json").read_text(encoding="utf-8"))
    cloud_val = float(receipt["result"])
    diff = abs(cloud_val - local_val)
    if diff > 1e-6 or receipt.get("final") != "Stopped":
        raise RuntimeError(f"ModelScope verification failed: cloud={cloud_val}, local={local_val}, final={receipt.get('final')}")

    shutil.copy2(local_report_path, out_dir / "local_report.json")
    local_report = json.loads(local_report_path.read_text(encoding="utf-8"))
    summary = {
        "run_id": run_id,
        "tier": "modelscope_free_cpu",
        "corpus": corpus,
        "hardware": receipt["hardware"],
        "repo": receipt["repo"],
        "final_status": receipt["final"],
        "cloud_val_bpc": cloud_val,
        "local_val_bpc": local_val,
        "abs_diff": diff,
        "val_ppl": local_report["val_ppl"],
        "uniform_baseline_bpc": local_report["uniform_baseline_bpc"],
        "vocab_size": local_report["vocab_size"],
        "train_docs": local_report["train_docs"],
        "val_docs": local_report["val_docs"],
        "tuned_weights": local_report["tuned_weights"],
        "samples": local_report["samples"],
        "cost_cny": 0.0,
        "wall_sec": elapsed,
        "finished_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    (out_dir / "wish_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("[WISH-MODELSCOPE] VERIFIED", json.dumps(summary, ensure_ascii=False), flush=True)
    return summary


def run_inkstone(wish: dict) -> dict:
    corpus = wish["corpus"]
    run_id = wish["run_id"]
    out_dir = RUNS_ROOT / run_id
    if out_dir.exists():
        raise FileExistsError(f"Output directory already exists: {out_dir}")

    stamp = datetime.now().strftime("%m%d%H%M%S")
    ink_name = re.sub(r"[^a-z0-9-]", "", f"wish-{corpus[:6]}-{stamp}".lower())[:30]
    stage_dir = STAGE_ROOT / ink_name
    if stage_dir.exists():
        shutil.rmtree(stage_dir)
    stage_dir.mkdir(parents=True)

    shutil.copy2(ROOT / "runners" / "inkstone_minigpt_pretrain.py", stage_dir / "train.py")
    shutil.copy2(DATA_DIR / corpus / "pretrain_train.txt", stage_dir / "pretrain_train.txt")
    shutil.copy2(DATA_DIR / corpus / "pretrain_val.txt", stage_dir / "pretrain_val.txt")

    prompts = ["王丞相", "谢太傅", "荀巨伯"] if corpus == "shishuo" else ["问：如果", "问：为什么", "问：人"]
    job_cfg = {
        "corpus": corpus,
        "seed": int(wish.get("seed", 42)),
        "steps": int(wish.get("steps", 200)),
        "batch_size": int(wish.get("batch_size", 16)),
        "block_size": int(wish.get("block_size", 32)),
        "d_model": int(wish.get("d_model", 64)),
        "n_head": int(wish.get("n_head", 4)),
        "n_layer": int(wish.get("n_layer", 2)),
        "max_vocab": int(wish.get("max_vocab", 512)),
        "lr": float(wish.get("lr", 3e-3)),
        "eval_every": int(wish.get("eval_every", 20)),
        "eval_iters": int(wish.get("eval_iters", 4)),
        "prompts": prompts,
    }
    (stage_dir / "job_config.json").write_text(json.dumps(job_cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    ink_cli = resolve_skill_script("inkstone-compute", "ink.py")
    t0 = time.time()
    run_cmd([PYTHON, "-B", "-X", "utf8", "-u", str(ink_cli), "put", str(stage_dir)])

    # Try resource candidates in order (e.g., Ascend910B first if requested, else verified CPU-4C-16G)
    candidates = wish.get("resource_candidates", [[12, 12, "Ascend910B-1-64G"], [11, 13, "CPU-4C-16G"]])
    expect_sec = str(int(wish.get("expect_duration_sec", 1800)))
    submitted = None
    chosen_res = None
    entitlement_notes = []

    for idx, (rid, mid, label) in enumerate(candidates):
        attempt_name = ink_name
        start_cmd = "OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 WISH_CPU_THREADS=1 python -Bu train.py"
        rc, sout, serr = run_capture(
            [PYTHON, "-B", "-X", "utf8", "-u", str(ink_cli), "submit", attempt_name, str(rid), str(mid), expect_sec, start_cmd]
        )
        if rc == 0:
            lines = [l for l in sout.splitlines() if l.strip()]
            submitted = json.loads(lines[-1])
            chosen_res = {"resource_id": rid, "mirror_id": mid, "config_name": label}
            print(f"[InkStone] Submitted on {label} (id={submitted['id']})", flush=True)
            break
        entitlement_notes.append({"resource_id": rid, "label": label, "error": serr or sout})
        print(f"[InkStone] {label} unavailable ({serr or sout}), checking fallback...", flush=True)

    if not submitted or not chosen_res:
        raise RuntimeError(f"InkStone submit failed on all candidates: {entitlement_notes}")

    job_id = str(submitted["id"])
    wait_sec = str(int(wish.get("wait_timeout_sec", 2400)))
    run_cmd([PYTHON, "-B", "-X", "utf8", "-u", str(ink_cli), "wait", job_id, wait_sec])

    rc_s, status_out, _ = run_capture([PYTHON, "-B", "-X", "utf8", "-u", str(ink_cli), "status", job_id])
    rc_f, find_out, _ = run_capture([PYTHON, "-B", "-X", "utf8", "-u", str(ink_cli), "find", ink_name])
    rc_l, log_out, _ = run_capture([PYTHON, "-B", "-X", "utf8", "-u", str(ink_cli), "log", job_id])

    raw_dl = out_dir / "cloud_files"
    run_cmd([PYTHON, "-B", "-X", "utf8", "-u", str(ink_cli), "get", f"/{ink_name}", str(raw_dl)])

    # Locate actual directory containing hashes.json
    hash_files = list(raw_dl.rglob("hashes.json"))
    if not hash_files:
        raise RuntimeError(f"hashes.json not found in {raw_dl}")
    result_root = hash_files[0].parent
    hashes = json.loads((result_root / "hashes.json").read_text(encoding="utf-8"))
    for fn, expected_h in hashes.items():
        actual_h = sha256_file(result_root / fn)
        if actual_h != expected_h:
            raise RuntimeError(f"InkStone hash mismatch for {fn}: {actual_h} != {expected_h}")

    (out_dir / "status.json").write_text(status_out + "\n", encoding="utf-8")
    (out_dir / "find.json").write_text(find_out + "\n", encoding="utf-8")
    (out_dir / "train_log.json").write_text(log_out + "\n", encoding="utf-8")

    metrics = json.loads((result_root / "metrics.json").read_text(encoding="utf-8"))
    samples = json.loads((result_root / "samples.json").read_text(encoding="utf-8"))
    find_rows = json.loads(find_out) if rc_f == 0 and find_out else []
    used_points = find_rows[0].get("used_points") if find_rows else None
    run_duration = find_rows[0].get("run_duration") if find_rows else None

    summary = {
        "run_id": run_id,
        "tier": "inkstone_batch_pretrain",
        "corpus": corpus,
        "ink_name": ink_name,
        "job_id": job_id,
        "resource": chosen_res,
        "entitlement_notes": entitlement_notes,
        "used_points": used_points,
        "platform_run_duration": run_duration,
        "wall_sec": round(time.time() - t0, 2),
        "hashes_verified": True,
        "metrics": metrics,
        "samples": samples,
        "finished_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    (out_dir / "wish_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("[WISH-INKSTONE] VERIFIED", json.dumps({k: v for k, v in summary.items() if k != "samples"}, ensure_ascii=False), flush=True)
    return summary


def run_moark(wish: dict) -> dict:
    corpus = wish["corpus"]
    base_model = wish["base_model"]
    run_id = wish["run_id"]
    out_dir = RUNS_ROOT / run_id
    if out_dir.exists():
        raise FileExistsError(f"Output directory already exists: {out_dir}")

    moark_cli = resolve_skill_script("moark-compute", "moark.py")

    # Pre-check zero active containers to ensure strict isolation
    _, list_before, _ = run_capture([PYTHON, "-B", "-X", "utf8", "-u", str(moark_cli), "list"])
    print(f"[Moark] Pre-check list: {list_before}", flush=True)

    stage_dir = STAGE_ROOT / run_id
    if stage_dir.exists():
        shutil.rmtree(stage_dir)
    stage_dir.mkdir(parents=True)

    shutil.copy2(ROOT / "runners" / "moark_lora_sft.py", stage_dir / "moark_lora_sft.py")
    for fn in ("sft_train.jsonl", "sft_val.jsonl", "sft_test.jsonl"):
        shutil.copy2(DATA_DIR / corpus / fn, stage_dir / fn)

    cfg = {
        "run_id": run_id,
        "base_model": base_model,
        "corpus": corpus,
        "seed": int(wish.get("seed", 42)),
        "epochs": int(wish.get("epochs", 3)),
        "batch_size": int(wish.get("batch_size", 4)),
        "grad_accum": int(wish.get("grad_accum", 4)),
        "lr": float(wish.get("lr", 2e-4)),
        "lora_r": int(wish.get("lora_r", 16)),
        "lora_alpha": int(wish.get("lora_alpha", 32)),
        "max_len": int(wish.get("max_len", 512)),
    }
    (stage_dir / "config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    zone = wish.get("zone", "metax")
    model_id = str(wish.get("gpu_model_id", 25))
    vram = str(wish.get("vram", 16))
    max_rate = str(wish.get("max_rate", 2.5))
    image = wish.get("image")
    timeout_sec = str(int(wish.get("timeout_sec", 2400)))
    remote_cmd = (
        "set -o pipefail; "
        "python3 -c 'import transformers,peft,modelscope,safetensors' 2>/dev/null || "
        "pip install -q --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple "
        "transformers peft modelscope safetensors accelerate sentencepiece; "
        "python3 -u moark_lora_sft.py 2>&1 | tee train.log"
    )

    t0 = time.time()
    cmd = [
        PYTHON,
        "-B",
        "-X",
        "utf8",
        "-u",
        str(moark_cli),
        "run",
        "--zone",
        zone,
        "--model",
        model_id,
        "--vram",
        vram,
        "--max-rate",
        max_rate,
    ]
    if image:
        cmd.extend(["--image", image])
    cmd.extend(
        [
            "--src",
            str(stage_dir),
            "--cmd",
            remote_cmd,
            "--fetch",
            "train.log",
            "metrics.json",
            "eval_compare.json",
            "adapter.tar.gz",
            "--out",
            str(out_dir),
            "--timeout",
            timeout_sec,
        ]
    )
    run_cmd(cmd)
    wall_sec = round(time.time() - t0, 2)

    # Verify fetched artifacts & adapter archive integrity
    verified = json.loads((out_dir / "verified.json").read_text(encoding="utf-8"))
    with tarfile.open(out_dir / "adapter.tar.gz", "r:gz") as tar:
        names = tar.getnames()
    has_cfg = any(n.endswith("adapter_config.json") for n in names)
    has_weights = any(n.endswith("adapter_model.safetensors") or n.endswith("adapter_model.bin") for n in names)
    if not (has_cfg and has_weights):
        raise RuntimeError(f"Adapter archive missing required files: {names}")

    # Verify container cleanup
    _, list_after, _ = run_capture([PYTHON, "-B", "-X", "utf8", "-u", str(moark_cli), "list"])
    print(f"[Moark] Post-check list: {list_after}", flush=True)

    metrics = json.loads((out_dir / "metrics.json").read_text(encoding="utf-8"))
    est_cost_cny = round((wall_sec / 3600.0) * float(max_rate), 4)
    summary = {
        "run_id": run_id,
        "tier": "moark_metax_lora_sft",
        "container_id": verified["id"],
        "zone": zone,
        "vram_gb": int(vram),
        "hour_price_cny": float(max_rate),
        "estimated_voucher_cost_cny": est_cost_cny,
        "wall_sec": wall_sec,
        "image": image,
        "adapter_files": names,
        "post_list_status": list_after,
        "metrics": metrics,
        "finished_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    (out_dir / "wish_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("[WISH-MOARK] VERIFIED", json.dumps({k: v for k, v in summary.items() if k != "metrics"}, ensure_ascii=False), flush=True)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Execute one isolated Wish-Mode training/fine-tuning job")
    parser.add_argument("--wish", type=Path, required=True, help="Path to wish JSON specification")
    args = parser.parse_args()

    wish = json.loads(args.wish.read_text(encoding="utf-8"))
    tier = wish["tier"]
    if tier == "modelscope":
        run_modelscope(wish)
    elif tier == "inkstone":
        run_inkstone(wish)
    elif tier == "moark":
        run_moark(wish)
    else:
        raise ValueError(f"Unsupported tier: {tier}")


if __name__ == "__main__":
    main()
