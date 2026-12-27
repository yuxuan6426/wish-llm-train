"""From-scratch ~1M-parameter Chinese MiniGPT causal Transformer pretraining.

Runs cleanly on InkStone Cloud Disk batch jobs (PyTorch 2.7+ CPU-4C-16G,
Ascend 910B torch_npu, or CUDA GPU) with automatic device detection and
full provenance logging in the script's own directory.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import time
from pathlib import Path

import torch
import torch.nn as nn
import torch.nn.functional as F

SCRIPT_DIR = Path(__file__).resolve().parent


def detect_device() -> tuple[torch.device, str]:
    try:
        import torch_npu  # type: ignore  # noqa: F401
        if hasattr(torch, "npu") and torch.npu.is_available():
            name = torch.npu.get_device_name(0)
            return torch.device("npu:0"), f"npu:{name}"
    except Exception:
        pass
    if torch.cuda.is_available():
        return torch.device("cuda:0"), f"cuda:{torch.cuda.get_device_name(0)}"
    # Single-thread OpenMP eliminates futex contention on shared multi-hundred-core K8s hosts
    n_threads = int(os.environ.get("WISH_CPU_THREADS", "1"))
    torch.set_num_threads(n_threads)
    try:
        torch.set_num_interop_threads(1)
    except RuntimeError:
        pass
    return torch.device("cpu"), f"cpu:threads={torch.get_num_threads()}"


class CausalSelfAttention(nn.Module):
    def __init__(self, d_model: int, n_head: int, block_size: int, dropout: float) -> None:
        super().__init__()
        assert d_model % n_head == 0
        self.n_head = n_head
        self.head_dim = d_model // n_head
        self.qkv = nn.Linear(d_model, 3 * d_model)
        self.proj = nn.Linear(d_model, d_model)
        self.attn_drop = nn.Dropout(dropout)
        self.resid_drop = nn.Dropout(dropout)
        mask = torch.tril(torch.ones(block_size, block_size)).view(1, 1, block_size, block_size)
        self.register_buffer("mask", mask)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        b, t, c = x.size()
        q, k, v = self.qkv(x).split(c, dim=2)
        q = q.view(b, t, self.n_head, self.head_dim).transpose(1, 2)
        k = k.view(b, t, self.n_head, self.head_dim).transpose(1, 2)
        v = v.view(b, t, self.n_head, self.head_dim).transpose(1, 2)
        att = (q @ k.transpose(-2, -1)) * (1.0 / math.sqrt(self.head_dim))
        att = att.masked_fill(self.mask[:, :, :t, :t] == 0, float("-inf"))
        att = self.attn_drop(F.softmax(att, dim=-1))
        y = att @ v
        y = y.transpose(1, 2).contiguous().view(b, t, c)
        return self.resid_drop(self.proj(y))


class Block(nn.Module):
    def __init__(self, d_model: int, n_head: int, block_size: int, dropout: float) -> None:
        super().__init__()
        self.ln1 = nn.LayerNorm(d_model)
        self.attn = CausalSelfAttention(d_model, n_head, block_size, dropout)
        self.ln2 = nn.LayerNorm(d_model)
        self.mlp = nn.Sequential(
            nn.Linear(d_model, 4 * d_model),
            nn.GELU(),
            nn.Linear(4 * d_model, d_model),
            nn.Dropout(dropout),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = x + self.attn(self.ln1(x))
        x = x + self.mlp(self.ln2(x))
        return x


class MiniGPT(nn.Module):
    def __init__(
        self,
        vocab_size: int,
        block_size: int = 64,
        d_model: int = 128,
        n_head: int = 4,
        n_layer: int = 4,
        dropout: float = 0.1,
    ) -> None:
        super().__init__()
        self.block_size = block_size
        self.tok_emb = nn.Embedding(vocab_size, d_model)
        self.pos_emb = nn.Embedding(block_size, d_model)
        self.drop = nn.Dropout(dropout)
        self.blocks = nn.ModuleList(
            [Block(d_model, n_head, block_size, dropout) for _ in range(n_layer)]
        )
        self.ln_f = nn.LayerNorm(d_model)
        self.head = nn.Linear(d_model, vocab_size, bias=False)
        self.apply(self._init_weights)
        self.head.weight = self.tok_emb.weight  # weight tying

    @staticmethod
    def _init_weights(module: nn.Module) -> None:
        if isinstance(module, (nn.Linear, nn.Embedding)):
            nn.init.normal_(module.weight, mean=0.0, std=0.02)
            if isinstance(module, nn.Linear) and module.bias is not None:
                nn.init.zeros_(module.bias)

    def forward(self, idx: torch.Tensor, targets: torch.Tensor | None = None):
        b, t = idx.size()
        pos = torch.arange(0, t, dtype=torch.long, device=idx.device)
        x = self.drop(self.tok_emb(idx) + self.pos_emb(pos))
        for blk in self.blocks:
            x = blk(x)
        logits = self.head(self.ln_f(x))
        loss = None
        if targets is not None:
            loss = F.cross_entropy(logits.view(-1, logits.size(-1)), targets.view(-1))
        return logits, loss

    @torch.no_grad()
    def generate(
        self,
        idx: torch.Tensor,
        max_new_tokens: int = 64,
        temperature: float = 0.8,
        top_k: int = 20,
    ) -> torch.Tensor:
        self.eval()
        for _ in range(max_new_tokens):
            idx_cond = idx[:, -self.block_size :]
            logits, _ = self(idx_cond)
            logits = logits[:, -1, :] / max(temperature, 1e-5)
            if top_k > 0:
                v, _ = torch.topk(logits, min(top_k, logits.size(-1)))
                logits[logits < v[:, [-1]]] = float("-inf")
            probs = F.softmax(logits, dim=-1)
            nxt = torch.multinomial(probs, num_samples=1)
            idx = torch.cat((idx, nxt), dim=1)
        return idx


def sample_batch(data: torch.Tensor, batch_size: int, block_size: int, device: torch.device):
    ix = torch.randint(0, len(data) - block_size - 1, (batch_size,))
    x = torch.stack([data[i : i + block_size] for i in ix])
    y = torch.stack([data[i + 1 : i + 1 + block_size] for i in ix])
    return x.to(device), y.to(device)


@torch.no_grad()
def evaluate(model: MiniGPT, data: torch.Tensor, batch_size: int, block_size: int, device: torch.device, iters: int = 25) -> float:
    model.eval()
    losses = []
    for _ in range(iters):
        x, y = sample_batch(data, batch_size, block_size, device)
        _, loss = model(x, y)
        losses.append(float(loss.item()))
    model.train()
    return sum(losses) / len(losses)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    os.chdir(SCRIPT_DIR)
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("job_config.json"))
    parser.add_argument("--steps", type=int, default=None)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args()

    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    seed = int(cfg.get("seed", 42))
    steps = 20 if args.smoke else int(args.steps or cfg.get("steps", 800))
    batch_size = 16 if args.smoke else int(cfg.get("batch_size", 32))
    block_size = int(cfg.get("block_size", 64))
    d_model = int(cfg.get("d_model", 128))
    n_head = int(cfg.get("n_head", 4))
    n_layer = int(cfg.get("n_layer", 4))
    lr = float(cfg.get("lr", 1.8e-3))
    eval_every = 10 if args.smoke else int(cfg.get("eval_every", 50))
    prompts: list[str] = cfg.get("prompts", ["王丞相", "谢太傅"])

    random.seed(seed)
    torch.manual_seed(seed)
    device, device_info = detect_device()
    print(f"[MiniGPT] corpus={cfg['corpus']} device={device_info} torch={torch.__version__} steps={steps}", flush=True)

    train_text = Path(cfg.get("train_file", "pretrain_train.txt")).read_text(encoding="utf-8")
    val_text = Path(cfg.get("val_file", "pretrain_val.txt")).read_text(encoding="utf-8")

    from collections import Counter
    max_vocab = int(cfg.get("max_vocab", 800))
    freq = Counter(train_text)
    top_chars = [ch for ch, _ in freq.most_common(max_vocab - 1)]
    UNK = "\uFFFD"
    chars = [UNK] + top_chars
    stoi = {ch: i for i, ch in enumerate(chars)}
    itos = {i: ch for i, ch in enumerate(chars)}

    def encode(s: str) -> list[int]:
        return [stoi.get(c, 0) for c in s]

    def decode(ids: list[int]) -> str:
        return "".join(itos[i] for i in ids if i != 0)

    train_data = torch.tensor(encode(train_text), dtype=torch.long)
    val_data = torch.tensor(encode(val_text), dtype=torch.long)
    unk_ratio = round(float((val_data == 0).float().mean().item()), 4)

    model = MiniGPT(
        vocab_size=len(chars),
        block_size=block_size,
        d_model=d_model,
        n_head=n_head,
        n_layer=n_layer,
    ).to(device)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[MiniGPT] vocab={len(chars)} (val_unk={unk_ratio:.2%}) params={n_params:,} train_chars={len(train_data):,} val_chars={len(val_data):,}", flush=True)

    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.01)

    def lr_at(step: int) -> float:
        warmup = max(10, int(steps * 0.08))
        if step < warmup:
            return lr * (step + 1) / warmup
        prog = (step - warmup) / max(1, steps - warmup)
        return lr * (0.1 + 0.9 * 0.5 * (1.0 + math.cos(math.pi * prog)))

    def capture_samples(tag: str) -> dict[str, str]:
        torch.manual_seed(seed + 99)
        out = {}
        for p in prompts:
            ids = encode(p)
            if not ids:
                ids = [1]
            x = torch.tensor([ids], dtype=torch.long, device=device)
            y = model.generate(x, max_new_tokens=48, temperature=0.8, top_k=20)
            out[p] = decode(y[0].tolist())
        return out

    eval_iters = int(cfg.get("eval_iters", 6))
    t0 = time.time()
    loss_curve: list[dict] = []
    samples_timeline: dict[str, dict[str, str]] = {}

    init_train = evaluate(model, train_data, batch_size, block_size, device, iters=eval_iters)
    init_val = evaluate(model, val_data, batch_size, block_size, device, iters=eval_iters)
    loss_curve.append({"step": 0, "train_loss": round(init_train, 4), "val_loss": round(init_val, 4), "val_ppl": round(math.exp(min(init_val, 20)), 2), "elapsed_sec": 0.0})
    samples_timeline["step_0"] = capture_samples("step_0")
    print(f"step=0 train_loss={init_train:.4f} val_loss={init_val:.4f} val_ppl={math.exp(min(init_val, 20)):.2f}", flush=True)

    mid_step = steps // 2
    model.train()
    for step in range(1, steps + 1):
        cur_lr = lr_at(step)
        for pg in optimizer.param_groups:
            pg["lr"] = cur_lr
        x, y = sample_batch(train_data, batch_size, block_size, device)
        _, loss = model(x, y)
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()

        if step == 1:
            print(f"step=1/{steps} train_loss={float(loss.item()):.4f} elapsed={time.time()-t0:.2f}s", flush=True)
        if step % eval_every == 0 or step == steps:
            tr_l = evaluate(model, train_data, batch_size, block_size, device, iters=eval_iters)
            va_l = evaluate(model, val_data, batch_size, block_size, device, iters=eval_iters)
            va_ppl = math.exp(min(va_l, 20))
            elapsed = round(time.time() - t0, 2)
            loss_curve.append({"step": step, "train_loss": round(tr_l, 4), "val_loss": round(va_l, 4), "val_ppl": round(va_ppl, 2), "elapsed_sec": elapsed})
            Path("loss_curve.json").write_text(json.dumps(loss_curve, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"step={step}/{steps} lr={cur_lr:.5f} train_loss={tr_l:.4f} val_loss={va_l:.4f} val_ppl={va_ppl:.2f} elapsed={elapsed}s", flush=True)
        if step == mid_step:
            samples_timeline[f"step_{mid_step}"] = capture_samples(f"step_{mid_step}")

    samples_timeline[f"step_{steps}"] = capture_samples(f"step_{steps}")
    total_sec = round(time.time() - t0, 2)

    final_point = loss_curve[-1]
    metrics = {
        "corpus": cfg["corpus"],
        "device": device_info,
        "torch_version": torch.__version__,
        "vocab_size": len(chars),
        "n_params": n_params,
        "d_model": d_model,
        "n_head": n_head,
        "n_layer": n_layer,
        "block_size": block_size,
        "batch_size": batch_size,
        "steps": steps,
        "train_chars": int(len(train_data)),
        "val_chars": int(len(val_data)),
        "init_val_loss": loss_curve[0]["val_loss"],
        "init_val_ppl": loss_curve[0]["val_ppl"],
        "final_train_loss": final_point["train_loss"],
        "final_val_loss": final_point["val_loss"],
        "final_val_ppl": final_point["val_ppl"],
        "val_loss_drop": round(loss_curve[0]["val_loss"] - final_point["val_loss"], 4),
        "elapsed_sec": total_sec,
        "tokens_processed": steps * batch_size * block_size,
    }

    Path("metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    Path("loss_curve.json").write_text(json.dumps(loss_curve, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    Path("samples.json").write_text(json.dumps(samples_timeline, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    torch.save({"model_state": model.state_dict(), "stoi": stoi, "config": cfg, "metrics": metrics}, "ckpt.pt")

    outputs = ["metrics.json", "loss_curve.json", "samples.json", "ckpt.pt"]
    hashes = {fn: sha256_file(Path(fn)) for fn in outputs}
    Path("hashes.json").write_text(json.dumps(hashes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("[MiniGPT] DONE", json.dumps(metrics, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
