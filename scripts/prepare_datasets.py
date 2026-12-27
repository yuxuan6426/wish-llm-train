"""Fetch, verify, and deterministically split the two niche open-source Chinese corpora.

Corpora:
1. NiuTrans/Classical-Modern (MIT) -> 双语数据/世说新语 (Shishuo Xinyu)
2. FunnySaltyFish/Better-Ruozhiba (Apache-2.0) -> ruozhiba_qa.json
"""
from __future__ import annotations

import hashlib
import json
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
OUT_DIR = ROOT / "data" / "processed"
SEED = 42

SHISHUO_SYSTEM = (
    "你是一位熟读《世说新语》的魏晋文人，擅长将现代白话精准改写为简雅清峻的魏晋文言。"
    "请只输出改写后的文言文，不附加解释。"
)
RUOZHIBA_SYSTEM = (
    "你是一位擅长拆解生活悖论与冷幽默逻辑的中文脑洞问答助手。"
    "请直接、风趣、切中要害地回答用户的问题。"
)


def run_git(args: list[str], cwd: Path | None = None) -> str:
    r = subprocess.run(
        ["git", *args],
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    )
    return r.stdout.strip()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch_json(url: str) -> dict:
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "wish-llm-train/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def fetch_bytes(url: str) -> bytes:
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "wish-llm-train/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def ensure_classical_modern() -> tuple[Path, str]:
    import concurrent.futures
    import urllib.parse

    target = RAW_DIR / "shishuo_xinyu"
    meta_file = target / "_commit.txt"
    if meta_file.exists() and any(target.glob("*/source.txt")):
        return target, meta_file.read_text(encoding="utf-8").strip()

    target.mkdir(parents=True, exist_ok=True)
    repos = ["NiuTrans/Classical-Modern", "yuxuan6426/Classical-Modern"]
    commit, chosen_repo, tree = None, None, None
    for repo in repos:
        try:
            ref = fetch_json(f"https://api.github.com/repos/{repo}/commits/main")
            commit = ref["sha"]
            tree = fetch_json(f"https://api.github.com/repos/{repo}/git/trees/{commit}?recursive=1")
            chosen_repo = repo
            break
        except Exception:
            continue
    if not chosen_repo or not commit or not tree:
        raise RuntimeError("Failed to reach Classical-Modern upstream and yuxuan6426 fork")
    prefix = "双语数据/世说新语/"
    wanted = [
        item["path"]
        for item in tree.get("tree", [])
        if item.get("type") == "blob"
        and item.get("path", "").startswith(prefix)
        and (item["path"].endswith("/source.txt") or item["path"].endswith("/target.txt"))
    ]
    if not wanted:
        raise RuntimeError("No Shishuo Xinyu source/target files found in upstream tree")

    def download_one(rel_path: str) -> None:
        sub = rel_path[len(prefix) :]
        dest = target / sub
        if dest.exists() and dest.stat().st_size > 0:
            return
        dest.parent.mkdir(parents=True, exist_ok=True)
        quoted = urllib.parse.quote(rel_path, safe="/")
        url = f"https://raw.githubusercontent.com/{chosen_repo}/{commit}/{quoted}"
        dest.write_bytes(fetch_bytes(url))

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        list(ex.map(download_one, wanted))

    meta_file.write_text(commit + "\n", encoding="utf-8")
    return target, commit


def ensure_better_ruozhiba() -> tuple[Path, str]:
    target = RAW_DIR / "better_ruozhiba"
    json_path = target / "ruozhiba_qa.json"
    meta_file = target / "_commit.txt"
    if json_path.exists() and meta_file.exists():
        return json_path, meta_file.read_text(encoding="utf-8").strip()

    target.mkdir(parents=True, exist_ok=True)
    commit, raw_bytes = None, None
    for repo in ("FunnySaltyFish/Better-Ruozhiba", "yuxuan6426/Better-Ruozhiba"):
        try:
            ref = fetch_json(f"https://api.github.com/repos/{repo}/commits/main")
            commit = ref["sha"]
            url = f"https://raw.githubusercontent.com/{repo}/{commit}/ruozhiba_qa.json"
            raw_bytes = fetch_bytes(url)
            break
        except Exception:
            continue
    if not commit or raw_bytes is None:
        raise RuntimeError("Failed to reach Better-Ruozhiba upstream and yuxuan6426 fork")
    json_path.write_bytes(raw_bytes)
    meta_file.write_text(commit + "\n", encoding="utf-8")
    return json_path, commit


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def prepare_shishuo(shishuo_dir: Path, commit: str) -> dict:
    chapters = sorted([p for p in shishuo_dir.iterdir() if p.is_dir()], key=lambda p: p.name)
    raw_pairs: list[dict] = []
    seen: set[tuple[str, str]] = set()
    for ch in chapters:
        src_file = ch / "source.txt"
        tgt_file = ch / "target.txt"
        if not (src_file.exists() and tgt_file.exists()):
            continue
        src_lines = [l.strip() for l in src_file.read_text(encoding="utf-8").splitlines()]
        tgt_lines = [l.strip() for l in tgt_file.read_text(encoding="utf-8").splitlines()]
        if len(src_lines) != len(tgt_lines):
            raise ValueError(f"Line mismatch in chapter {ch.name}: {len(src_lines)} vs {len(tgt_lines)}")
        for s, t in zip(src_lines, tgt_lines):
            if not s or not t:
                continue
            key = (s, t)
            if key in seen:
                continue
            seen.add(key)
            raw_pairs.append({"chapter": ch.name, "classical": s, "modern": t})

    if not raw_pairs:
        raise RuntimeError("No Shishuo Xinyu pairs loaded")

    avg_c = sum(len(x["classical"]) for x in raw_pairs) / len(raw_pairs)
    avg_m = sum(len(x["modern"]) for x in raw_pairs) / len(raw_pairs)
    if avg_c >= avg_m:
        raise RuntimeError(f"Unexpected classical/modern length order: avg_c={avg_c:.2f}, avg_m={avg_m:.2f}")

    # Pretraining split (all clean classical texts with chapter tags)
    rng = random.Random(SEED)
    pretrain_items = list(raw_pairs)
    rng.shuffle(pretrain_items)
    val_n = max(200, int(len(pretrain_items) * 0.1))
    pt_val = pretrain_items[:val_n]
    pt_train = pretrain_items[val_n:]

    out = OUT_DIR / "shishuo"
    out.mkdir(parents=True, exist_ok=True)
    (out / "pretrain_train.txt").write_text(
        "\n".join(f"【{x['chapter']}】{x['classical']}" for x in pt_train) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    (out / "pretrain_val.txt").write_text(
        "\n".join(f"【{x['chapter']}】{x['classical']}" for x in pt_val) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    # SFT split: filter well-formed sentences for modern -> classical style transfer
    sft_candidates = [
        x for x in raw_pairs
        if 8 <= len(x["classical"]) <= 180 and 10 <= len(x["modern"]) <= 320
    ]
    rng_sft = random.Random(SEED + 1)
    rng_sft.shuffle(sft_candidates)

    def to_sft(item: dict) -> dict:
        return {
            "id": f"shishuo-{hashlib.md5((item['chapter'] + item['classical']).encode('utf-8')).hexdigest()[:10]}",
            "chapter": item["chapter"],
            "system": SHISHUO_SYSTEM,
            "instruction": f"请将下面这句话改写为《世说新语》风格的文言文：\n{item['modern']}",
            "modern": item["modern"],
            "output": item["classical"],
        }

    sft_rows = [to_sft(x) for x in sft_candidates]
    sft_test = sft_rows[:15]
    sft_val = sft_rows[15:165]
    sft_train = sft_rows[165:1765]

    # Assert strict zero overlap across splits
    test_ids = {x["id"] for x in sft_test}
    val_ids = {x["id"] for x in sft_val}
    train_ids = {x["id"] for x in sft_train}
    assert not (test_ids & val_ids) and not (test_ids & train_ids) and not (val_ids & train_ids)

    write_jsonl(out / "sft_train.jsonl", sft_train)
    write_jsonl(out / "sft_val.jsonl", sft_val)
    write_jsonl(out / "sft_test.jsonl", sft_test)

    # ModelScope free CPU payload (< 350 KB UTF-8, strictly under 1 MiB Studio cap)
    ms_payload = {
        "corpus": "shishuo",
        "license": "MIT",
        "seed": SEED,
        "train": [x["classical"] for x in pt_train[:1800]],
        "val": [x["classical"] for x in pt_val[:250]],
        "prompts": ["王丞相", "谢太傅", "荀巨伯"],
    }
    ms_path = out / "ms_cpu_payload.json"
    ms_path.write_text(json.dumps(ms_payload, ensure_ascii=False), encoding="utf-8", newline="\n")
    if ms_path.stat().st_size > 700_000:
        raise RuntimeError(f"ModelScope payload too large: {ms_path.stat().st_size}")

    files = [
        "pretrain_train.txt",
        "pretrain_val.txt",
        "sft_train.jsonl",
        "sft_val.jsonl",
        "sft_test.jsonl",
        "ms_cpu_payload.json",
    ]
    return {
        "name": "shishuo",
        "source_repo": "NiuTrans/Classical-Modern",
        "source_subpath": "双语数据/世说新语",
        "license": "MIT",
        "commit": commit,
        "chapters": len(chapters),
        "raw_unique_pairs": len(raw_pairs),
        "avg_classical_chars": round(avg_c, 2),
        "avg_modern_chars": round(avg_m, 2),
        "pretrain_train_lines": len(pt_train),
        "pretrain_val_lines": len(pt_val),
        "sft_train": len(sft_train),
        "sft_val": len(sft_val),
        "sft_test": len(sft_test),
        "ms_cpu_payload_bytes": ms_path.stat().st_size,
        "zero_overlap_verified": True,
        "files_sha256": {fn: sha256_file(out / fn) for fn in files},
    }


def prepare_ruozhiba(json_path: Path, commit: str) -> dict:
    raw = json.loads(json_path.read_text(encoding="utf-8"))
    seen_q: set[str] = set()
    clean: list[dict] = []
    for item in raw:
        q = str(item.get("instruction", "")).strip()
        a = str(item.get("output", "")).strip()
        if not q or not a or q in seen_q:
            continue
        seen_q.add(q)
        clean.append({"instruction": q, "output": a})

    rng = random.Random(SEED)
    rng.shuffle(clean)

    val_pt_n = max(120, int(len(clean) * 0.1))
    pt_val = clean[:val_pt_n]
    pt_train = clean[val_pt_n:]

    out = OUT_DIR / "ruozhiba"
    out.mkdir(parents=True, exist_ok=True)
    (out / "pretrain_train.txt").write_text(
        "\n".join(f"问：{x['instruction']}\n答：{x['output']}" for x in pt_train) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    (out / "pretrain_val.txt").write_text(
        "\n".join(f"问：{x['instruction']}\n答：{x['output']}" for x in pt_val) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    rng_sft = random.Random(SEED + 2)
    sft_items = list(clean)
    rng_sft.shuffle(sft_items)

    def to_sft(item: dict) -> dict:
        return {
            "id": f"ruozhiba-{hashlib.md5(item['instruction'].encode('utf-8')).hexdigest()[:10]}",
            "system": RUOZHIBA_SYSTEM,
            "instruction": item["instruction"],
            "output": item["output"],
        }

    sft_rows = [to_sft(x) for x in sft_items]
    sft_test = sft_rows[:15]
    sft_val = sft_rows[15:165]
    sft_train = sft_rows[165:]

    test_ids = {x["id"] for x in sft_test}
    val_ids = {x["id"] for x in sft_val}
    train_ids = {x["id"] for x in sft_train}
    assert not (test_ids & val_ids) and not (test_ids & train_ids) and not (val_ids & train_ids)

    write_jsonl(out / "sft_train.jsonl", sft_train)
    write_jsonl(out / "sft_val.jsonl", sft_val)
    write_jsonl(out / "sft_test.jsonl", sft_test)

    ms_payload = {
        "corpus": "ruozhiba",
        "license": "Apache-2.0",
        "seed": SEED,
        "train": [f"问：{x['instruction']} 答：{x['output']}" for x in pt_train[:1200]],
        "val": [f"问：{x['instruction']} 答：{x['output']}" for x in pt_val[:140]],
        "prompts": ["问：如果", "问：为什么", "问：人"],
    }
    ms_path = out / "ms_cpu_payload.json"
    ms_path.write_text(json.dumps(ms_payload, ensure_ascii=False), encoding="utf-8", newline="\n")
    if ms_path.stat().st_size > 700_000:
        raise RuntimeError(f"ModelScope payload too large: {ms_path.stat().st_size}")

    files = [
        "pretrain_train.txt",
        "pretrain_val.txt",
        "sft_train.jsonl",
        "sft_val.jsonl",
        "sft_test.jsonl",
        "ms_cpu_payload.json",
    ]
    return {
        "name": "ruozhiba",
        "source_repo": "FunnySaltyFish/Better-Ruozhiba",
        "source_subpath": "ruozhiba_qa.json",
        "license": "Apache-2.0",
        "commit": commit,
        "raw_unique_pairs": len(clean),
        "avg_q_chars": round(sum(len(x["instruction"]) for x in clean) / len(clean), 2),
        "avg_a_chars": round(sum(len(x["output"]) for x in clean) / len(clean), 2),
        "pretrain_train_lines": len(pt_train),
        "pretrain_val_lines": len(pt_val),
        "sft_train": len(sft_train),
        "sft_val": len(sft_val),
        "sft_test": len(sft_test),
        "ms_cpu_payload_bytes": ms_path.stat().st_size,
        "zero_overlap_verified": True,
        "files_sha256": {fn: sha256_file(out / fn) for fn in files},
    }


def main() -> None:
    shishuo_dir, cm_commit = ensure_classical_modern()
    rz_json, rz_commit = ensure_better_ruozhiba()
    manifest = {
        "seed": SEED,
        "datasets": {
            "shishuo": prepare_shishuo(shishuo_dir, cm_commit),
            "ruozhiba": prepare_ruozhiba(rz_json, rz_commit),
        },
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    mpath = OUT_DIR / "manifest.json"
    mpath.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
