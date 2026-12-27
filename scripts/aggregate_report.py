"""Aggregate all 8 isolated Wish-Mode runs into sanitized JSON/Markdown reports and figures."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "runs"
RES = ROOT / "results"


def load_json(path: Path) -> dict | list | None:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def find_ink_loss_curve(run_dir: Path) -> list[dict]:
    hits = list(run_dir.rglob("loss_curve.json"))
    if not hits:
        return []
    return json.loads(hits[0].read_text(encoding="utf-8"))


def render_figures(ink_runs: list[dict], moark_runs: list[dict]) -> list[str]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    created: list[str] = []
    RES.mkdir(parents=True, exist_ok=True)

    # Figure 1: Training & Validation Loss Curves (InkStone from-scratch + Moark 2x2 LoRA)
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2), dpi=140)
    fig.patch.set_facecolor("#FFFFFF")

    ax0 = axes[0]
    ax0.set_facecolor("#FAFAFA")
    palette_ink = {"shishuo": "#9E1B32", "ruozhiba": "#1D4ED8"}
    label_ink = {"shishuo": "《世说新语》MiniGPT 从零预训练", "ruozhiba": "Better-Ruozhiba MiniGPT 从零预训练"}
    for r in ink_runs:
        corpus = r["corpus"]
        curve = r.get("loss_curve", [])
        if not curve:
            continue
        xs = [p["step"] for p in curve]
        ys_val = [p["val_loss"] for p in curve]
        ys_tr = [p["train_loss"] for p in curve]
        c = palette_ink.get(corpus, "#333333")
        ax0.plot(xs, ys_val, color=c, lw=2.3, marker="o", ms=3.5, label=f"{label_ink.get(corpus, corpus)} (Val)")
        ax0.plot(xs, ys_tr, color=c, lw=1.2, ls="--", alpha=0.65, label=f"{label_ink.get(corpus, corpus)} (Train)")
    ax0.set_title("Tier 2 · 书生端砚：135K 中文 MiniGPT 从零预训练曲线", fontsize=11.5, fontweight="bold", pad=10)
    ax0.set_xlabel("Training Step", fontsize=10)
    ax0.set_ylabel("Cross-Entropy Loss", fontsize=10)
    ax0.grid(True, linestyle=":", alpha=0.5)
    ax0.legend(fontsize=8.2, frameon=True, facecolor="#FFFFFF")

    ax1 = axes[1]
    ax1.set_facecolor("#FAFAFA")
    palette_m = {
        "05-moark-qwen05b-shishuo": ("#C2410C", "Qwen2.5-0.5B × 世说新语"),
        "06-moark-qwen05b-ruozhiba": ("#0284C7", "Qwen2.5-0.5B × 弱智吧"),
        "07-moark-qwen15b-shishuo": ("#9E1B32", "Qwen2.5-1.5B × 世说新语"),
        "08-moark-qwen15b-ruozhiba": ("#1D4ED8", "Qwen2.5-1.5B × 弱智吧"),
    }
    for r in moark_runs:
        rid = r["run_id"]
        curve = r["metrics"].get("loss_curve", [])
        pts = [p for p in curve if "val_loss" in p]
        if not pts:
            continue
        xs = [p["epoch"] for p in pts]
        ys = [p["val_loss"] for p in pts]
        c, lbl = palette_m.get(rid, ("#444444", rid))
        ls = "--" if "05b" in rid else "-"
        ax1.plot(xs, ys, color=c, lw=2.3, ls=ls, marker="s", ms=4.5, label=lbl)
    ax1.set_title("Tier 3 · 模力方舟沐曦 C550：2×2 隔离 LoRA 验证 Loss", fontsize=11.5, fontweight="bold", pad=10)
    ax1.set_xlabel("Epoch", fontsize=10)
    ax1.set_ylabel("Assistant-Only Val Loss", fontsize=10)
    ax1.grid(True, linestyle=":", alpha=0.5)
    ax1.legend(fontsize=8.5, frameon=True, facecolor="#FFFFFF")

    plt.tight_layout(pad=2.0)
    f1 = RES / "wish-llm-loss-curves.png"
    fig.savefig(f1, dpi=140, facecolor="#FFFFFF")
    plt.close(fig)
    created.append(str(f1))

    # Figure 2: Before vs After Evaluation Matrix (PPL & Char-F1)
    if moark_runs:
        fig2, (bx0, bx1) = plt.subplots(1, 2, figsize=(13.5, 5.2), dpi=140)
        fig2.patch.set_facecolor("#FFFFFF")
        labels = []
        b_ppl, a_ppl = [], []
        b_f1, a_f1 = [], []
        short_map = {
            "05-moark-qwen05b-shishuo": "0.5B\n世说新语",
            "06-moark-qwen05b-ruozhiba": "0.5B\n弱智吧",
            "07-moark-qwen15b-shishuo": "1.5B\n世说新语",
            "08-moark-qwen15b-ruozhiba": "1.5B\n弱智吧",
        }
        for r in moark_runs:
            m = r["metrics"]
            labels.append(short_map.get(r["run_id"], r["run_id"]))
            b_ppl.append(m["before_val_ppl"])
            a_ppl.append(m["after_val_ppl"])
            b_f1.append(m["before_test_char_f1"] * 100.0)
            a_f1.append(m["after_test_char_f1"] * 100.0)

        x = np.arange(len(labels))
        w = 0.36
        bx0.set_facecolor("#FAFAFA")
        rects1 = bx0.bar(x - w / 2, b_ppl, w, label="微调前 (Base)", color="#94A3B8")
        rects2 = bx0.bar(x + w / 2, a_ppl, w, label="微调后 (LoRA)", color="#9E1B32")
        for rct in list(rects1) + list(rects2):
            h = rct.get_height()
            bx0.annotate(f"{h:.1f}", (rct.get_x() + rct.get_width() / 2, h), ha="center", va="bottom", fontsize=8.5, xytext=(0, 3), textcoords="offset points")
        bx0.set_xticks(x)
        bx0.set_xticklabels(labels, fontsize=9.5)
        bx0.set_ylabel("Held-out Perplexity (越低越好)", fontsize=10)
        bx0.set_title("2×2 隔离 LoRA：验证集困惑度（PPL）微调前后对比", fontsize=11.2, fontweight="bold", pad=10)
        bx0.grid(True, axis="y", linestyle=":", alpha=0.5)
        bx0.legend(fontsize=9, frameon=True, facecolor="#FFFFFF")

        bx1.set_facecolor("#FAFAFA")
        r3 = bx1.bar(x - w / 2, b_f1, w, label="微调前 (Base)", color="#94A3B8")
        r4 = bx1.bar(x + w / 2, a_f1, w, label="微调后 (LoRA)", color="#1D4ED8")
        for rct in list(r3) + list(r4):
            h = rct.get_height()
            bx1.annotate(f"{h:.1f}%", (rct.get_x() + rct.get_width() / 2, h), ha="center", va="bottom", fontsize=8.5, xytext=(0, 3), textcoords="offset points")
        bx1.set_xticks(x)
        bx1.set_xticklabels(labels, fontsize=9.5)
        bx1.set_ylabel("15 题盲测字级 F1（%，越高越贴近参考）", fontsize=10)
        bx1.set_title("2×2 隔离 LoRA：15 道独立盲测题字级 F1 前后对比", fontsize=11.2, fontweight="bold", pad=10)
        bx1.grid(True, axis="y", linestyle=":", alpha=0.5)
        bx1.legend(fontsize=9, frameon=True, facecolor="#FFFFFF")

        plt.tight_layout(pad=2.0)
        f2 = RES / "wish-llm-eval-matrix.png"
        fig2.savefig(f2, dpi=140, facecolor="#FFFFFF")
        plt.close(fig2)
        created.append(str(f2))

    return created


def main() -> None:
    manifest = load_json(ROOT / "data" / "processed" / "manifest.json") or {}
    ms_runs, ink_runs, moark_runs = [], [], []

    for run_dir in sorted(RUNS.iterdir()) if RUNS.exists() else []:
        if not run_dir.is_dir():
            continue
        s = load_json(run_dir / "wish_summary.json")
        if not s:
            continue
        tier = s.get("tier")
        if tier == "modelscope_free_cpu":
            ms_runs.append(s)
        elif tier == "inkstone_batch_pretrain":
            s["loss_curve"] = find_ink_loss_curve(run_dir)
            ink_runs.append(s)
        elif tier == "moark_metax_lora_sft":
            s["eval_compare"] = load_json(run_dir / "eval_compare.json") or []
            moark_runs.append(s)

    figures = render_figures(ink_runs, moark_runs)

    # Build sanitized summary JSON
    summary = {
        "datasets": manifest.get("datasets", {}),
        "tier1_modelscope_cpu": ms_runs,
        "tier2_inkstone_pretrain": [
            {k: v for k, v in r.items() if k != "loss_curve"} for r in ink_runs
        ],
        "tier3_moark_lora_2x2": [
            {
                "run_id": r["run_id"],
                "base_model": r["metrics"]["base_model"],
                "corpus": r["metrics"]["corpus"],
                "gpu_name": r["metrics"]["gpu_name"],
                "peak_vram_gb": r["metrics"]["peak_vram_gb"],
                "train_sec": r["metrics"]["train_sec"],
                "wall_sec": r["wall_sec"],
                "estimated_voucher_cost_cny": r["estimated_voucher_cost_cny"],
                "before_val_loss": r["metrics"]["before_val_loss"],
                "after_val_loss": r["metrics"]["after_val_loss"],
                "before_val_ppl": r["metrics"]["before_val_ppl"],
                "after_val_ppl": r["metrics"]["after_val_ppl"],
                "val_ppl_reduction_pct": r["metrics"]["val_ppl_reduction_pct"],
                "before_test_char_f1": r["metrics"]["before_test_char_f1"],
                "after_test_char_f1": r["metrics"]["after_test_char_f1"],
                "adapter_tar_mb": r["metrics"]["adapter_tar_mb"],
                "trainable_ratio_pct": r["metrics"]["trainable_ratio_pct"],
                "top_examples": r["eval_compare"][:5],
            }
            for r in moark_runs
        ],
        "figures": [Path(p).name for p in figures],
    }

    RES.mkdir(parents=True, exist_ok=True)
    (RES / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Build Markdown summary report
    lines = ["# 三平台 × 双语料 × 8 次隔离实机训练汇总报告\n"]
    lines.append("## 1. Tier 1 · 魔搭免费 CPU 创空间（0 元零依赖统计 LM）\n")
    lines.append("| Run ID | 语料 | 硬件 | 均匀基线 BPC | 验证 BPC (云/本机) | 验证 PPL | 费用 | 终态 |")
    lines.append("| :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- |")
    for r in ms_runs:
        lines.append(
            f"| `{r['run_id']}` | `{r['corpus']}` | `{r['hardware']}` | {r['uniform_baseline_bpc']:.4f} | "
            f"{r['cloud_val_bpc']:.6f} (Δ={r['abs_diff']:.1e}) | {r['val_ppl']:.2f} | 0 元 | `{r['final_status']}` |"
        )

    lines.append("\n## 2. Tier 2 · 书生·端砚批处理（PyTorch 135K MiniGPT 从零预训练）\n")
    lines.append("| Run ID | 语料 | 实际硬件 | 参数量 | 步数 | 初始 Val Loss/PPL | 终态 Val Loss/PPL | 耗时(s) | 消耗算力点 |")
    lines.append("| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for r in ink_runs:
        m = r["metrics"]
        lines.append(
            f"| `{r['run_id']}` | `{r['corpus']}` | `{r['resource']['config_name']}` ({m['device']}) | "
            f"{m['n_params']:,} | {m['steps']} | {m['init_val_loss']:.3f} / {m['init_val_ppl']:.1f} | "
            f"{m['final_val_loss']:.3f} / {m['final_val_ppl']:.1f} | {m['elapsed_sec']} | {r.get('used_points')} |"
        )

    lines.append("\n## 3. Tier 3 · 模力方舟沐曦 C550（2×2 隔离 LoRA 微调矩阵）\n")
    lines.append("| Run ID | 底座 | 语料 | 峰值显存 | Val Loss (前→后) | Val PPL (前→后 / 降幅) | 盲测 F1 (前→后) | 训练耗时(s) | 估算券费(元) |")
    lines.append("| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for r in moark_runs:
        m = r["metrics"]
        lines.append(
            f"| `{r['run_id']}` | `{m['base_model']}` | `{m['corpus']}` | {m['peak_vram_gb']} GB | "
            f"{m['before_val_loss']:.3f} → {m['after_val_loss']:.3f} | "
            f"{m['before_val_ppl']:.2f} → {m['after_val_ppl']:.2f} (-{m['val_ppl_reduction_pct']}%) | "
            f"{m['before_test_char_f1']*100:.1f}% → {m['after_test_char_f1']*100:.1f}% | "
            f"{m['train_sec']} | {r['estimated_voucher_cost_cny']:.2f} |"
        )

    lines.append("\n## 4. 典型盲测同题前后对照摘录\n")
    for r in moark_runs:
        m = r["metrics"]
        lines.append(f"### `{r['run_id']}` ({m['base_model']} × {m['corpus']})\n")
        for ex in r["eval_compare"][:3]:
            q = ex["instruction"].replace("\n", " ")
            lines.append(f"- **题目**：{q}")
            lines.append(f"  - **参考**：{ex['reference']}")
            lines.append(f"  - **微调前**：{ex['before']}")
            lines.append(f"  - **微调后**：{ex['after']}\n")

    (RES / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"figures": figures, "ms": len(ms_runs), "ink": len(ink_runs), "moark": len(moark_runs)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
