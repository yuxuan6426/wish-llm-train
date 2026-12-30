<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/cover-en-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/cover-en-light.svg" />
    <img alt="wish-llm-train — One-Prompt Isolated Three-Cloud Small-LLM Training & LoRA Fine-Tuning" src="docs/assets/cover-en-light.svg" width="100%" />
  </picture>
</p>

<p align="center">
  <a href="README.md">简体中文</a> · <strong>English</strong> · <a href="https://yuxuan6426.github.io/wish-llm-train/?lang=en">Interactive Product Site</a> · <a href="docs/SETUP_KEYS.md">Key Setup</a> · <a href="https://github.com/yuxuan6426/eve-of-rsi/blob/main/README.en.md">ShengSheng · Eve of RSI (ASC 2.0 v2.2)</a>
</p>

<p align="center">
  <img alt="Release v1.0.0" src="https://img.shields.io/badge/Release-v1.0.0-C2410C?style=flat-square" />
  <img alt="3 Clouds 8 Isolated Runs" src="https://img.shields.io/badge/Verified-3%20Clouds%20%C2%B7%208%20Isolated%20Runs-1E3A5F?style=flat-square" />
  <img alt="6 Open Weights" src="https://img.shields.io/badge/Weights-6%20Open%20Checkpoints-0F172A?style=flat-square" />
  <img alt="MIT License" src="https://img.shields.io/badge/License-MIT-334155?style=flat-square" />
</p>

---

> **"Compress free CPU tiers, monthly compute credits, and expiring GPU vouchers into one prompt."**
>
> **Cloud credits routinely expire unused not because compute is scarce, but because provisioning containers, splitting corpora, running blind evaluations, and remembering to tear instances down eats an entire weekend.**

**`wish-llm-train`** unifies ModelScope free CPU Studios, Intern Discovery (InkStone) batch compute, and Moark MetaX C550 GPU containers into one reproducible open-source toolchain—driving 8 strictly isolated runs, in-memory best-checkpoint rollback, SHA-256 artifact retrieval, and verified `Stopped` / `instances: 0` cleanup. Both `inkstone-compute` and `moark-compute` are featured as packaged cloud-GPU cells in **[ShengSheng · Eve of RSI (ASC 2.0 v2.2)](https://github.com/yuxuan6426/eve-of-rsi)** `workspace-showcase`.

## Why Use It? Four Concrete Benefits

| The Pain You Hit Today | How `wish-llm-train` Solves It | What You Gain Immediately |
| :--- | :--- | :--- |
| **1. Three clouds mean three incompatible consoles** | `wish_probe.py` & `wish_run.py` orchestrate three portable skills behind one uniform interface | **Single-prompt cross-cloud runs**: compare ModelScope, InkStone, and Moark under identical splits |
| **2. Shared boxes contaminate VRAM and caches** | Launches a clean isolated job/container per `(platform, model, corpus)` with pinned zero-overlap splits | **8 strictly isolated verified runs**: reproducible metrics with exact local parity |
| **3. Overfitting or forgotten GPUs drain vouchers** | Rolls LoRA back to lowest validation loss before blind eval; auto-stops/deletes confirming `instances: 0` | **4 LoRAs + 2 MiniGPTs for ~1.42 CNY total**: zero leaked idle charges |
| **4. Dead corpus URLs or missing trained weights** | Publishes all 6 weights (~197 MB) on GitHub Release & ModelScope Hub plus fork-mirrored datasets | **Instant local replay**: compare checkpoints offline with `scripts/try_weights.py` |

## AI-Native One-Click Entry (Paste into Any Coding Agent)

```text
Set up and probe wish-llm-train (three-cloud isolated small-LLM training & LoRA toolchain).

[Reference Paths]
- Repository: https://github.com/yuxuan6426/wish-llm-train
- Key Setup: https://github.com/yuxuan6426/wish-llm-train/blob/main/docs/SETUP_KEYS.md
- Spec: https://github.com/yuxuan6426/wish-llm-train/blob/main/WISH_SPEC.md
- Field Report: https://letters.yuxuan.wiki/posts/wish-mode-llm-train-three-clouds/

[Steps]
1. Clone into a permanent local directory (Windows: D:\wish-llm-train; macOS/Linux: ~/wish-llm-train).
2. Read docs/SETUP_KEYS.md and run `python scripts/install_skills.py` and `python scripts/wish_probe.py`.
3. Pause if any required environment variable is missing (never write keys to files).
4. Once probes pass and I approve, run `python scripts/prepare_datasets.py` and `python scripts/wish_run.py --all`, verify SHA-256 artifacts, and confirm all remote instances are stopped or deleted.
```

## How It Works

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-en-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/workflow-en-light.svg" />
    <img alt="Single-Prompt Isolated Training, Blind Eval, and Teardown Loop" src="docs/assets/workflow-en-light.svg" width="90%" />
  </picture>
</p>

1. **Probe & Split**: Validates credentials and fetches pinned commits of *Shishuo Xinyu* (MIT) and *Better-Ruozhiba* (Apache-2.0) with automatic fork fallback.
2. **8 Isolated Cloud Runs**: Runs every `(platform, model, corpus)` pair in its own clean job or container.
3. **Best-Loss Rollback & Teardown**: Evaluates the lowest validation-loss weights, verifies SHA-256 downloads, and confirms `Stopped` / `instances: 0`.

## Verified Results & Open Artifacts

- **ModelScope Free CPU (2 runs, 0 CNY)**: Trigram LM validation BPC `11.23 → 7.86` & `11.36 → 6.84` (`Δ=0.0` vs local replay), both `Stopped`.
- **Intern Discovery CPU-4C-16G (2 runs, 0 points)**: 135K MiniGPT 240 steps in `20.5 s`: val PPL `510.0 → 32.5` (−93.6%) & `502.0 → 83.0` (−83.5%).
- **Moark MetaX C550 16GB (4 runs, ~1.42 CNY total)**: `Qwen2.5-0.5B` (PPL `16.74 → 8.65` / `7.32 → 6.48`) and `Qwen2.5-1.5B` (PPL `11.38 → 5.61` / `5.13 → 4.42`), all confirmed `instances: 0`.
- **6 Open Weights (~197 MB)**: [GitHub Release v1.0.0](https://github.com/yuxuan6426/wish-llm-train/releases/tag/v1.0.0) · [ModelScope Public Hub](https://www.modelscope.cn/models/yuxuan6426/wish-llm-train-weights) · 4 standalone vector figures in [results/figures/](results/figures/).

## Companion Skills & ASC 2.0 Ecosystem

| Skill / Ecosystem | Role | Links |
| :--- | :--- | :--- |
| **`modelscope-compute`** | Free `2vCPU/8GB` CPU Studio, pure Python stdlib with auto-stop | [Repo](https://github.com/yuxuan6426/modelscope-compute) · [Site](https://yuxuan6426.github.io/modelscope-compute/?lang=en) |
| **`inkstone-compute`** | Intern Discovery batch wrapper with `OMP_NUM_THREADS=1` protection | [Repo](https://github.com/yuxuan6426/inkstone-compute) · [Site](https://yuxuan6426.github.io/inkstone-compute/?lang=en) |
| **`moark-compute`** | On-demand MetaX C550 GPU CLI over encrypted SSH/SFTP (`instances: 0`) | [Repo](https://github.com/yuxuan6426/moark-compute) · [Site](https://yuxuan6426.github.io/moark-compute/?lang=en) |
| **ShengSheng · Eve of RSI** | `inkstone-compute` & `moark-compute` packaged in the v2.2 16-cell showcase | [eve-of-rsi](https://github.com/yuxuan6426/eve-of-rsi) · [workspace-showcase](https://github.com/yuxuan6426/eve-of-rsi/blob/workspace-showcase/README.en.md) |

## 3-Minute Quickstart

```bash
git clone https://github.com/yuxuan6426/wish-llm-train.git ~/wish-llm-train
cd ~/wish-llm-train
python scripts/install_skills.py
python scripts/wish_probe.py
```

## License & Acknowledgements

Code and skills under **[MIT License](LICENSE)**; corpora retain their MIT and Apache-2.0 licenses (mirrors: [Classical-Modern](https://github.com/yuxuan6426/Classical-Modern) · [Better-Ruozhiba](https://github.com/yuxuan6426/Better-Ruozhiba)).

Thanks to **[Intern Discovery](https://intern-ai.org.cn/)**, **[Moark / Gitee AI](https://ai.gitee.com/)**, **[MetaX](https://www.metax-tech.com/)**, and **[ModelScope](https://www.modelscope.cn/)** for compute & GPU voucher support, and to **[Qwen2.5](https://github.com/QwenLM/Qwen2.5)**, **[PyTorch](https://pytorch.org/)**, **[Hugging Face Transformers](https://github.com/huggingface/transformers)** / **PEFT** / **Accelerate** / **Safetensors**, **[NiuTrans/Classical-Modern](https://github.com/NiuTrans/Classical-Modern)**, and **[FunnySaltyFish/Better-Ruozhiba](https://github.com/FunnySaltyFish/Better-Ruozhiba)**.
