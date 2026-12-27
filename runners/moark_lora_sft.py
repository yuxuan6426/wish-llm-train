"""Isolated LoRA SFT & Before/After Blind Eval runner for Moark Metax C550 (ms-swift image).

Self-contained transparent PyTorch + PEFT + Transformers + ModelScope runner:
1. Probes GPU hardware (mx-smi / torch.cuda) and library versions
2. Pulls base Qwen2.5 Instruct model from ModelScope Hub (fast in mainland China)
3. Evaluates BEFORE-SFT held-out assistant-only loss/PPL + 15 fixed blind test prompts
4. Trains LoRA (r=16, alpha=32, all linear projections) with cosine LR & step logging
5. Evaluates AFTER-SFT held-out assistant-only loss/PPL + same 15 blind test prompts
6. Packs LoRA adapter into adapter.tar.gz and writes metrics.json & eval_compare.json
"""
from __future__ import annotations

import json
import math
import os
import random
import subprocess
import tarfile
import time
from pathlib import Path

import torch
from torch.utils.data import DataLoader, Dataset


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def build_prompt_and_full(tokenizer, row: dict, max_len: int) -> tuple[list[int], list[int]]:
    prompt_msgs = [
        {"role": "system", "content": row["system"]},
        {"role": "user", "content": row["instruction"]},
    ]
    full_msgs = [
        *prompt_msgs,
        {"role": "assistant", "content": row["output"]},
    ]
    prompt_text = tokenizer.apply_chat_template(prompt_msgs, tokenize=False, add_generation_prompt=True)
    full_text = tokenizer.apply_chat_template(full_msgs, tokenize=False, add_generation_prompt=False)
    prompt_ids = tokenizer(prompt_text, add_special_tokens=False)["input_ids"]
    full_ids = tokenizer(full_text, add_special_tokens=False)["input_ids"]
    if len(full_ids) > max_len:
        full_ids = full_ids[:max_len]
    prompt_len = min(len(prompt_ids), len(full_ids))
    labels = [-100] * prompt_len + full_ids[prompt_len:]
    return full_ids, labels


class SFTDataset(Dataset):
    def __init__(self, tokenizer, rows: list[dict], max_len: int) -> None:
        self.samples = []
        for r in rows:
            ids, labels = build_prompt_and_full(tokenizer, r, max_len)
            if any(x != -100 for x in labels):
                self.samples.append((ids, labels))

    def __len__(self) -> int:
        return len(self.samples)

    def __getitem__(self, idx: int):
        return self.samples[idx]


def make_collate(pad_id: int):
    def collate(batch):
        max_l = max(len(ids) for ids, _ in batch)
        input_ids = torch.full((len(batch), max_l), pad_id, dtype=torch.long)
        attention_mask = torch.zeros((len(batch), max_l), dtype=torch.long)
        labels = torch.full((len(batch), max_l), -100, dtype=torch.long)
        for i, (ids, lbs) in enumerate(batch):
            l = len(ids)
            input_ids[i, :l] = torch.tensor(ids, dtype=torch.long)
            attention_mask[i, :l] = 1
            labels[i, :l] = torch.tensor(lbs, dtype=torch.long)
        return {"input_ids": input_ids, "attention_mask": attention_mask, "labels": labels}
    return collate


@torch.no_grad()
def evaluate_loss(model, loader: DataLoader, device: torch.device, dtype: torch.dtype) -> tuple[float, float]:
    model.eval()
    total_loss = 0.0
    total_tokens = 0
    for batch in loader:
        input_ids = batch["input_ids"].to(device)
        attention_mask = batch["attention_mask"].to(device)
        labels = batch["labels"].to(device)
        with torch.amp.autocast(device_type="cuda", dtype=dtype):
            out = model(input_ids=input_ids, attention_mask=attention_mask, labels=labels)
        # Count supervised tokens (shifted by 1 in CausalLM loss)
        n_tok = int((labels[:, 1:] != -100).sum().item())
        if n_tok > 0:
            total_loss += float(out.loss.item()) * n_tok
            total_tokens += n_tok
    avg = total_loss / max(total_tokens, 1)
    return avg, math.exp(min(avg, 20.0))


@torch.no_grad()
def run_blind_eval(model, tokenizer, rows: list[dict], device: torch.device, max_new_tokens: int = 160) -> list[dict]:
    model.eval()
    outputs = []
    for row in rows:
        msgs = [
            {"role": "system", "content": row["system"]},
            {"role": "user", "content": row["instruction"]},
        ]
        text = tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        inputs = tokenizer(text, return_tensors="pt").to(device)
        gen = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            temperature=None,
            top_p=None,
            top_k=None,
            pad_token_id=tokenizer.pad_token_id,
            eos_token_id=tokenizer.eos_token_id,
        )
        new_ids = gen[0][inputs["input_ids"].shape[1] :]
        ans = tokenizer.decode(new_ids, skip_special_tokens=True).strip()
        outputs.append({"id": row["id"], "response": ans, "chars": len(ans)})
    return outputs


def char_f1(pred: str, ref: str) -> float:
    p = [c for c in pred if not c.isspace()]
    r = [c for c in ref if not c.isspace()]
    if not p or not r:
        return 0.0
    from collections import Counter
    pc, rc = Counter(p), Counter(r)
    common = sum((pc & rc).values())
    if common == 0:
        return 0.0
    prec = common / len(p)
    rec = common / len(r)
    return 2 * prec * rec / (prec + rec)


def probe_mx_smi() -> str:
    try:
        r = subprocess.run(["mx-smi"], capture_output=True, text=True, timeout=10)
        return (r.stdout or r.stderr).strip()[:1200]
    except Exception as exc:
        return f"mx-smi unavailable: {exc}"


def main() -> None:
    cfg = json.loads(Path("config.json").read_text(encoding="utf-8"))
    seed = int(cfg.get("seed", 42))
    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)

    assert torch.cuda.is_available(), "CUDA/MACA GPU device is required"
    device = torch.device("cuda:0")
    gpu_name = torch.cuda.get_device_name(0)
    vram_gb = round(torch.cuda.get_device_properties(0).total_memory / (1024**3), 2)
    dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16

    import modelscope
    import peft
    import transformers
    from modelscope import snapshot_download
    from peft import LoraConfig, get_peft_model
    from transformers import AutoModelForCausalLM, AutoTokenizer

    print(
        f"[Moark-LoRA] run={cfg['run_id']} model={cfg['base_model']} corpus={cfg['corpus']} "
        f"gpu={gpu_name} ({vram_gb}GB) dtype={dtype} torch={torch.__version__} "
        f"transformers={transformers.__version__} peft={peft.__version__}",
        flush=True,
    )

    t_start = time.time()
    t_dl0 = time.time()
    model_dir = snapshot_download(cfg["base_model"])
    dl_sec = round(time.time() - t_dl0, 2)
    print(f"[Moark-LoRA] downloaded {cfg['base_model']} to {model_dir} in {dl_sec}s", flush=True)

    tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        model_dir,
        torch_dtype=dtype,
        trust_remote_code=True,
    ).to(device)
    model.config.use_cache = True

    train_rows = load_jsonl(Path("sft_train.jsonl"))
    val_rows = load_jsonl(Path("sft_val.jsonl"))
    test_rows = load_jsonl(Path("sft_test.jsonl"))

    max_len = int(cfg.get("max_len", 512))
    batch_size = int(cfg.get("batch_size", 4))
    grad_accum = int(cfg.get("grad_accum", 4))
    epochs = int(cfg.get("epochs", 3))
    lr = float(cfg.get("lr", 2e-4))
    lora_r = int(cfg.get("lora_r", 16))
    lora_alpha = int(cfg.get("lora_alpha", 32))

    collate = make_collate(tokenizer.pad_token_id)
    train_ds = SFTDataset(tokenizer, train_rows, max_len)
    val_ds = SFTDataset(tokenizer, val_rows, max_len)
    train_loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, collate_fn=collate)
    val_loader = DataLoader(val_ds, batch_size=batch_size, shuffle=False, collate_fn=collate)

    # 1. BEFORE-SFT evaluation
    t_eb0 = time.time()
    before_val_loss, before_val_ppl = evaluate_loss(model, val_loader, device, dtype)
    before_preds = run_blind_eval(model, tokenizer, test_rows, device, max_new_tokens=160)
    print(
        f"[BEFORE] val_loss={before_val_loss:.4f} val_ppl={before_val_ppl:.2f} "
        f"eval_sec={time.time() - t_eb0:.1f}s",
        flush=True,
    )

    # 2. Inject LoRA
    model.config.use_cache = False
    model.gradient_checkpointing_enable()
    lora_cfg = LoraConfig(
        r=lora_r,
        lora_alpha=lora_alpha,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    )
    model = get_peft_model(model, lora_cfg)
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total_params = sum(p.numel() for p in model.parameters())
    print(f"[LoRA] trainable={trainable:,} / total={total_params:,} ({100.0 * trainable / total_params:.2f}%)", flush=True)

    total_opt_steps = max(1, math.ceil(len(train_loader) / grad_accum) * epochs)
    warmup_steps = max(5, int(total_opt_steps * 0.06))
    optimizer = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=lr, weight_decay=0.01)

    def lr_at(step: int) -> float:
        if step < warmup_steps:
            return lr * (step + 1) / warmup_steps
        prog = (step - warmup_steps) / max(1, total_opt_steps - warmup_steps)
        return lr * 0.5 * (1.0 + math.cos(math.pi * min(1.0, prog)))

    torch.cuda.reset_peak_memory_stats(device)
    t_tr0 = time.time()
    loss_curve = [{"step": 0, "epoch": 0.0, "val_loss": round(before_val_loss, 4), "val_ppl": round(before_val_ppl, 2)}]

    opt_step = 0
    running_loss = 0.0
    micro_count = 0
    eval_interval = max(10, total_opt_steps // 6)
    scaler = torch.amp.GradScaler("cuda", enabled=(dtype == torch.float16))
    best_val_loss = float("inf")
    best_val_step = 0
    best_lora_state: dict[str, torch.Tensor] | None = None

    model.train()
    optimizer.zero_grad(set_to_none=True)
    for ep in range(1, epochs + 1):
        for step_idx, batch in enumerate(train_loader, 1):
            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)
            labels = batch["labels"].to(device)
            with torch.amp.autocast(device_type="cuda", dtype=dtype):
                out = model(input_ids=input_ids, attention_mask=attention_mask, labels=labels)
                loss = out.loss / grad_accum
            if scaler.is_enabled():
                scaler.scale(loss).backward()
            else:
                loss.backward()
            running_loss += float(out.loss.item())
            micro_count += 1

            if step_idx % grad_accum == 0 or step_idx == len(train_loader):
                opt_step += 1
                cur_lr = lr_at(opt_step)
                for pg in optimizer.param_groups:
                    pg["lr"] = cur_lr
                if scaler.is_enabled():
                    scaler.unscale_(optimizer)
                    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                    scaler.step(optimizer)
                    scaler.update()
                else:
                    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
                    optimizer.step()
                optimizer.zero_grad(set_to_none=True)

                avg_tr = running_loss / max(micro_count, 1)
                running_loss = 0.0
                micro_count = 0
                ep_frac = round((ep - 1) + step_idx / len(train_loader), 3)

                is_eval = (opt_step % eval_interval == 0) or (opt_step == total_opt_steps)
                is_log = is_eval or (opt_step == 1) or (opt_step % max(1, eval_interval // 2) == 0)
                if is_log:
                    point = {"step": opt_step, "epoch": ep_frac, "train_loss": round(avg_tr, 4), "lr": round(cur_lr, 7)}
                    if is_eval:
                        vl, vp = evaluate_loss(model, val_loader, device, dtype)
                        point["val_loss"] = round(vl, 4)
                        point["val_ppl"] = round(vp, 2)
                        if vl < best_val_loss:
                            best_val_loss = vl
                            best_val_step = opt_step
                            best_lora_state = {
                                k: v.detach().cpu().clone()
                                for k, v in model.state_dict().items()
                                if "lora_" in k
                            }
                        model.train()
                    loss_curve.append(point)
                    print(f"[STEP {opt_step}/{total_opt_steps}] {json.dumps(point)}", flush=True)

    train_sec = round(time.time() - t_tr0, 2)
    peak_vram_gb = round(torch.cuda.max_memory_allocated(device) / (1024**3), 2)

    if best_lora_state is not None:
        model.load_state_dict(best_lora_state, strict=False)
        print(f"[LoRA] Restored best checkpoint from step={best_val_step} (val_loss={best_val_loss:.4f})", flush=True)

    # 3. AFTER-SFT evaluation
    model.config.use_cache = True
    model.gradient_checkpointing_disable()
    t_ea0 = time.time()
    after_val_loss, after_val_ppl = evaluate_loss(model, val_loader, device, dtype)
    after_preds = run_blind_eval(model, tokenizer, test_rows, device, max_new_tokens=160)
    print(
        f"[AFTER] val_loss={after_val_loss:.4f} val_ppl={after_val_ppl:.2f} "
        f"eval_sec={time.time() - t_ea0:.1f}s",
        flush=True,
    )

    # 4. Pack LoRA adapter (weights + config only for lean verified SFTP fetch)
    adapter_dir = Path("adapter")
    adapter_dir.mkdir(exist_ok=True)
    model.save_pretrained(str(adapter_dir))
    with tarfile.open("adapter.tar.gz", "w:gz") as tar:
        tar.add(adapter_dir, arcname="adapter")
    adapter_mb = round(Path("adapter.tar.gz").stat().st_size / (1024**2), 2)

    # 5. Build before/after comparison report
    comparisons = []
    before_f1s, after_f1s = [], []
    for row, bp, ap in zip(test_rows, before_preds, after_preds):
        bf1 = round(char_f1(bp["response"], row["output"]), 4)
        af1 = round(char_f1(ap["response"], row["output"]), 4)
        before_f1s.append(bf1)
        after_f1s.append(af1)
        comparisons.append(
            {
                "id": row["id"],
                "instruction": row["instruction"],
                "reference": row["output"],
                "before": bp["response"],
                "after": ap["response"],
                "before_chars": bp["chars"],
                "after_chars": ap["chars"],
                "ref_chars": len(row["output"]),
                "before_char_f1": bf1,
                "after_char_f1": af1,
            }
        )

    total_sec = round(time.time() - t_start, 2)
    metrics = {
        "run_id": cfg["run_id"],
        "base_model": cfg["base_model"],
        "corpus": cfg["corpus"],
        "gpu_name": gpu_name,
        "vram_total_gb": vram_gb,
        "peak_vram_gb": peak_vram_gb,
        "dtype": str(dtype),
        "torch_version": torch.__version__,
        "transformers_version": transformers.__version__,
        "peft_version": peft.__version__,
        "modelscope_version": getattr(modelscope, "__version__", "unknown"),
        "trainable_params": trainable,
        "total_params": total_params,
        "trainable_ratio_pct": round(100.0 * trainable / total_params, 3),
        "train_samples": len(train_ds),
        "val_samples": len(val_ds),
        "test_samples": len(test_rows),
        "epochs": epochs,
        "optimizer_steps": opt_step,
        "lora_r": lora_r,
        "lora_alpha": lora_alpha,
        "lr": lr,
        "before_val_loss": round(before_val_loss, 4),
        "before_val_ppl": round(before_val_ppl, 2),
        "after_val_loss": round(after_val_loss, 4),
        "after_val_ppl": round(after_val_ppl, 2),
        "val_loss_drop": round(before_val_loss - after_val_loss, 4),
        "val_ppl_reduction_pct": round(100.0 * (before_val_ppl - after_val_ppl) / max(before_val_ppl, 1e-6), 2),
        "before_test_char_f1": round(sum(before_f1s) / len(before_f1s), 4),
        "after_test_char_f1": round(sum(after_f1s) / len(after_f1s), 4),
        "before_avg_chars": round(sum(c["before_chars"] for c in comparisons) / len(comparisons), 1),
        "after_avg_chars": round(sum(c["after_chars"] for c in comparisons) / len(comparisons), 1),
        "ref_avg_chars": round(sum(c["ref_chars"] for c in comparisons) / len(comparisons), 1),
        "download_sec": dl_sec,
        "train_sec": train_sec,
        "total_sec": total_sec,
        "adapter_tar_mb": adapter_mb,
        "loss_curve": loss_curve,
        "mx_smi_head": probe_mx_smi()[:500],
    }

    Path("metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    Path("eval_compare.json").write_text(json.dumps(comparisons, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("[Moark-LoRA] COMPLETE", json.dumps({k: v for k, v in metrics.items() if k not in ("loss_curve", "mx_smi_head")}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
