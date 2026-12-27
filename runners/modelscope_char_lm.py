"""Zero-dependency pure-Python interpolated character-level Trigram LM.

Designed to run inside ModelScope free CPU Studio (python:3.11-slim, <1 MiB payload,
<180s timeout, stdlib only) and locally for bit-for-bit verification.
"""
from __future__ import annotations

import argparse
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

BOS = "\u0002"
EOS = "\u0003"


class InterpolatedCharTrigramLM:
    def __init__(self, alpha: float = 0.05) -> None:
        self.alpha = alpha
        self.uni: Counter[str] = Counter()
        self.bi: dict[str, Counter[str]] = defaultdict(Counter)
        self.tri: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
        self.bi_tot: Counter[str] = Counter()
        self.tri_tot: Counter[tuple[str, str]] = Counter()
        self.total_tokens = 0
        self.vocab_size = 1
        self.weights = (0.1, 0.3, 0.6)

    def fit(self, texts: list[str]) -> None:
        vocab: set[str] = {EOS}
        for t in texts:
            seq = [BOS, BOS, *list(t), EOS]
            vocab.update(seq)
            for i in range(2, len(seq)):
                c0, c1, c2 = seq[i - 2], seq[i - 1], seq[i]
                self.uni[c2] += 1
                self.bi[c1][c2] += 1
                self.bi_tot[c1] += 1
                self.tri[(c0, c1)][c2] += 1
                self.tri_tot[(c0, c1)] += 1
                self.total_tokens += 1
        self.vocab_size = len(vocab) + 1  # +1 for unseen <unk>

    def prob(self, c0: str, c1: str, c2: str, weights: tuple[float, float, float] | None = None) -> float:
        l1, l2, l3 = weights or self.weights
        a = self.alpha
        v = self.vocab_size
        p1 = (self.uni[c2] + a) / (self.total_tokens + a * v)
        bt = self.bi_tot[c1]
        p2 = (self.bi[c1][c2] + a) / (bt + a * v) if bt else p1
        tt = self.tri_tot[(c0, c1)]
        p3 = (self.tri[(c0, c1)][c2] + a) / (tt + a * v) if tt else p2
        return l1 * p1 + l2 * p2 + l3 * p3

    def eval_bpc(self, texts: list[str], weights: tuple[float, float, float] | None = None) -> tuple[float, int]:
        nll_bits = 0.0
        n_chars = 0
        for t in texts:
            seq = [BOS, BOS, *list(t), EOS]
            for i in range(2, len(seq)):
                p = self.prob(seq[i - 2], seq[i - 1], seq[i], weights)
                nll_bits += -math.log2(max(p, 1e-12))
                n_chars += 1
        return nll_bits / max(n_chars, 1), n_chars

    def tune_weights(self, dev_texts: list[str]) -> tuple[float, float, float]:
        candidates = [
            (0.05, 0.25, 0.70),
            (0.10, 0.30, 0.60),
            (0.15, 0.35, 0.50),
            (0.20, 0.40, 0.40),
            (0.25, 0.45, 0.30),
            (0.10, 0.45, 0.45),
        ]
        best_w = candidates[0]
        best_bpc = float("inf")
        for w in candidates:
            bpc, _ = self.eval_bpc(dev_texts, w)
            if bpc < best_bpc:
                best_bpc = bpc
                best_w = w
        self.weights = best_w
        return best_w

    def greedy_generate(self, prefix: str, max_chars: int = 36) -> str:
        seq = [BOS, BOS, *list(prefix)]
        out = list(prefix)
        for _ in range(max_chars):
            c0, c1 = seq[-2], seq[-1]
            cands = set(self.tri[(c0, c1)].keys()) | set(self.bi[c1].keys())
            if not cands:
                break
            nxt = max(cands, key=lambda ch: (self.prob(c0, c1, ch), ch))
            if nxt == EOS:
                break
            out.append(nxt)
            seq.append(nxt)
        return "".join(out)


def run_pipeline(payload: dict) -> dict:
    train_all: list[str] = payload["train"]
    val_texts: list[str] = payload["val"]
    prompts: list[str] = payload.get("prompts", [])

    # Reserve 10% of train as internal dev for interpolation tuning
    split = max(1, int(len(train_all) * 0.9))
    fit_texts, dev_texts = train_all[:split], train_all[split:]

    baseline_bpc = math.log2(len(set("".join(train_all)) | {EOS}) + 1)

    lm = InterpolatedCharTrigramLM(alpha=0.05)
    lm.fit(fit_texts)
    best_w = lm.tune_weights(dev_texts)

    # Refit on full train with tuned weights
    final_lm = InterpolatedCharTrigramLM(alpha=0.05)
    final_lm.fit(train_all)
    final_lm.weights = best_w

    train_bpc, train_chars = final_lm.eval_bpc(train_all[:200])
    val_bpc, val_chars = final_lm.eval_bpc(val_texts)
    val_ppl = 2.0 ** val_bpc
    samples = {p: final_lm.greedy_generate(p, max_chars=36) for p in prompts}

    return {
        "corpus": payload.get("corpus", "unknown"),
        "vocab_size": final_lm.vocab_size,
        "train_docs": len(train_all),
        "val_docs": len(val_texts),
        "train_tokens": final_lm.total_tokens,
        "val_eval_chars": val_chars,
        "uniform_baseline_bpc": round(baseline_bpc, 6),
        "tuned_weights": list(best_w),
        "train_bpc_sample": round(train_bpc, 6),
        "val_bpc": round(val_bpc, 6),
        "val_ppl": round(val_ppl, 4),
        "samples": samples,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("input.json"))
    parser.add_argument("--local-report", type=Path, default=None)
    args = parser.parse_args()

    payload = json.loads(args.input.read_text(encoding="utf-8"))
    summary = run_pipeline(payload)
    if args.local_report:
        args.local_report.parent.mkdir(parents=True, exist_ok=True)
        args.local_report.write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
    print(f"MS_CPU_RESULT={summary['val_bpc']:.6f}")


if __name__ == "__main__":
    main()
