# wish-llm-train

[中文](README.md) · [Product & Guide](https://yuxuan6426.github.io/wish-llm-train/?lang=en) · [Key Setup](docs/SETUP_KEYS.md) · [Field Report](https://letters.yuxuan.wiki/posts/wish-mode-llm-train-three-clouds/)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/cover-en-dark.svg">
  <img src="docs/assets/cover-en-light.svg" width="100%" alt="wish-llm-train · Train Small LLMs in One Prompt">
</picture>

## Compress Small-LLM Training and LoRA Fine-Tuning Into One Prompt

Free CPU tiers, monthly compute credits, and expiring GPU vouchers often go unused because container setup, dataset splitting, blind evaluation, and cleanup are tedious. This repository packages ModelScope free CPU, Intern Discovery (InkStone) batch compute, and Moark MetaX C550 GPU containers into a single portable toolchain so an AI Agent can probe credentials, run isolated experiments, verify artifacts, and destroy containers from one prompt.

**Explore live outputs**: open the [interactive product page](https://yuxuan6426.github.io/wish-llm-train/?lang=en) to switch between all three platforms and four lossless scientific SVG figures, or download all six trained weights from [GitHub Release v1.0.0](https://github.com/yuxuan6426/wish-llm-train/releases/tag/v1.0.0) and the [ModelScope Public Hub](https://www.modelscope.cn/models/yuxuan6426/wish-llm-train-weights).

<details><summary>Expand one-sentence AI Agent prompt and local commands</summary>

> Clone `https://github.com/yuxuan6426/wish-llm-train.git` into a fixed permanent workspace (`D:\wish-llm-train` on Windows or `~/wish-llm-train` on macOS/Linux). Read `docs/SETUP_KEYS.md`, run `python scripts/install_skills.py` and `python scripts/wish_probe.py`. Pause if any required environment variable is missing; once all probes pass, run `python scripts/prepare_datasets.py` and `python scripts/wish_run.py --all`, verify SHA-256 artifacts, and confirm all remote instances are stopped or deleted.

```bash
git clone https://github.com/yuxuan6426/wish-llm-train.git ~/wish-llm-train
cd ~/wish-llm-train
python scripts/install_skills.py
python scripts/wish_probe.py
```

</details>

## End-to-End Workflow

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-en-dark.svg">
  <img src="docs/assets/workflow-en-light.svg" width="100%" alt="Single-Prompt Isolated Training, Blind Eval, and Teardown Loop">
</picture>

1. **Probe and split**: `scripts/wish_probe.py` checks environment variables across all three platforms; `scripts/prepare_datasets.py` fetches pinned commits of *Shishuo Xinyu* (MIT) and *Better-Ruozhiba* (Apache-2.0) with automatic fork fallback and zero-overlap train/val/15-Q blind splits.
2. **Isolated cloud execution**: `scripts/wish_run.py` launches an independent job or GPU container for every platform/model/corpus combination across 8 verified runs.
3. **Rollback, retrieval, and teardown**: LoRA training rolls back in memory to the lowest validation loss before blind evaluation, retrieves SHA-256-verified weights, and confirms every remote Studio is `Stopped` and Moark container count is `0`.

## Standalone Compute Skill Repositories

All three portable skills live inside [skills/](skills/) and are also published as independent MIT repositories (`inkstone-compute` and `moark-compute` are also featured as packaged cloud-GPU cells in **[ShengSheng · Eve of RSI (ASC 2.0)](https://github.com/yuxuan6426/eve-of-rsi)** [`workspace-showcase`](https://github.com/yuxuan6426/eve-of-rsi/blob/workspace-showcase/README.en.md)):

- **modelscope-compute** · Free CPU Studio · [Repository](https://github.com/yuxuan6426/modelscope-compute) · [Product Page](https://yuxuan6426.github.io/modelscope-compute/?lang=en)  
  Pure Python standard-library automation for private `2vCPU/8GB` ModelScope CPU Studios with automatic stop cleanup.
- **inkstone-compute** · Intern Discovery Batch · [Repository](https://github.com/yuxuan6426/inkstone-compute) · [Product Page](https://yuxuan6426.github.io/inkstone-compute/?lang=en)  
  Portable wrapper around `discovery-ctl` and AK/SK with `OMP_NUM_THREADS=1` cgroup contention protection and SHA-256 artifact retrieval.
- **moark-compute** · Moark MetaX C550 GPU · [Repository](https://github.com/yuxuan6426/moark-compute) · [Product Page](https://yuxuan6426.github.io/moark-compute/?lang=en)  
  On-demand MetaX C550 16GB container CLI over encrypted SSH/SFTP with guaranteed post-run container deletion.

## Verified Results Across 8 Isolated Runs

- **ModelScope Free CPU (2 runs, 0 CNY)** · `01-ms-shishuo` / `02-ms-ruozhiba`  
  Interpolated trigram LM validation BPC dropped `11.23 → 7.86` and `11.36 → 6.84` (`Δ=0.0` vs local replay), both verified `Stopped`.
- **Intern Discovery CPU-4C-16G (2 runs, 0 points billed)** · `03-ink-shishuo` / `04-ink-ruozhiba`  
  135K MiniGPT trained 240 steps from scratch in `20.5 s`: validation PPL dropped `510.0 → 32.5` (−93.6%) and `502.0 → 83.0` (−83.5%).
- **Moark MetaX C550 16GB (4 runs, ~1.42 CNY voucher total)** · `05`–`08` 2×2 LoRA  
  `Qwen2.5-0.5B`: Shishuo PPL `16.74 → 8.65` (−48.3%, F1 `50.9% → 56.9%`), Ruozhiba PPL `7.32 → 6.48` (−11.5%, F1 `27.1% → 37.6%`); `Qwen2.5-1.5B`: Shishuo PPL `11.38 → 5.61` (−50.7%, F1 `52.2% → 59.9%`), Ruozhiba PPL `5.13 → 4.42` (−13.9%, F1 `37.5% → 41.5%`); all verified `instances: 0`.

## Open Weights, Corpus Mirrors, and Vector Figures

- **6 Trained Weights (~197 MB)** · [GitHub Release v1.0.0](https://github.com/yuxuan6426/wish-llm-train/releases/tag/v1.0.0) · [ModelScope Hub](https://www.modelscope.cn/models/yuxuan6426/wish-llm-train-weights)  
  Includes two MiniGPT `ckpt.pt` files, four Qwen2.5 LoRA `adapter.tar.gz` archives, `datasets-v1.0.0.tar.gz`, `SHA256SUMS.txt`, and local comparison runner `scripts/try_weights.py`.
- **Upstream Corpus Mirrors** · [Classical-Modern (MIT)](https://github.com/yuxuan6426/Classical-Modern) · [Better-Ruozhiba (Apache-2.0)](https://github.com/yuxuan6426/Better-Ruozhiba)  
  Used automatically as fallback mirrors by `scripts/prepare_datasets.py`.
- **4 Standalone Scientific Vector Figures** · [results/figures/](results/figures/)  
  Lossless MATLAB PRL SVG plots (SimSun CJK + Times New Roman) with source scripts in `scripts/generate_figures_matlab.m` and `scripts/generate_figures_svg.py`.

## License

Code and skills are released under the [MIT License](LICENSE). Upstream corpora retain their original MIT and Apache-2.0 licenses.

## Acknowledgements

This project and all six open trained weights were made possible by the following compute platforms, hardware partners, and open-source communities:

- **Compute Platforms & GPU Vouchers**  
  Thanks to **[Intern Discovery (书生·端砚)](https://intern-ai.org.cn/)** for monthly free compute points and batch job infrastructure; **[Moark (模力方舟 / Gitee AI)](https://ai.gitee.com/)** for on-demand GPU container hosting—with special thanks to **[MetaX (沐曦)](https://www.metax-tech.com/)** for providing the MetaX C550 GPU vouchers; and **[ModelScope (魔搭社区)](https://www.modelscope.cn/)** for free CPU Studio compute and public model hosting.
- **Upstream Base Models & Toolchains**  
  Thanks to **[Qwen2.5](https://github.com/QwenLM/Qwen2.5)** (`0.5B` / `1.5B` Instruct), **[PyTorch](https://pytorch.org/)**, **[Hugging Face Transformers](https://github.com/huggingface/transformers)**, **[PEFT](https://github.com/huggingface/peft)**, **[Accelerate](https://github.com/huggingface/accelerate)**, **[Safetensors](https://github.com/huggingface/safetensors)**, **[ModelScope](https://github.com/modelscope/modelscope)**, **[Paramiko](https://github.com/paramiko/paramiko)**, **[Requests](https://github.com/psf/requests)**, and the official `discovery-ctl` client.
- **Upstream Open Datasets**  
  Thanks to **[NiuTrans/Classical-Modern](https://github.com/NiuTrans/Classical-Modern)** (*Shishuo Xinyu* classical-modern Chinese parallel corpus, MIT) and **[FunnySaltyFish/Better-Ruozhiba](https://github.com/FunnySaltyFish/Better-Ruozhiba)** (curated Chinese QA dataset, Apache-2.0).

