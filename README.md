# wish-llm-train

[English](README.en.md) · [产品与用法](https://yuxuan6426.github.io/wish-llm-train/) · [配 Key 指南](docs/SETUP_KEYS.md) · [实战文章](https://letters.yuxuan.wiki/posts/wish-mode-llm-train-three-clouds/)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/cover-zh-dark.svg">
  <img src="docs/assets/cover-zh-light.svg" width="100%" alt="wish-llm-train · 一句话把小模型训完">
</picture>

## 把训练与微调压缩成发给 AI Agent 的一句话

很多人领了免费 CPU 算力、月度算力点和临期 GPU 代金券，却一直闲置到过期——真正挡路的往往不是算力，而是开容器、装依赖、切语料、写评估和防忘关机这些杂活。本仓库把魔搭免费 CPU、书生·端砚算力点与模力方舟沐曦 C550 GPU 的完整调度链路封装成一套独立开源工具链，配好环境变量后，发一句话就能让 AI Agent 跑完数据切分、隔离实训、同题盲测与关机回收。

**先看在线页面与实测产物**：打开 [互动产品页](https://yuxuan6426.github.io/wish-llm-train/) 切换三平台实测数据与 4 张独立科研矢量图；下载全部 6 份开源权重可前往 [GitHub Release v1.0.0](https://github.com/yuxuan6426/wish-llm-train/releases/tag/v1.0.0) 或国内免代理直连的 [魔搭公开模型仓](https://www.modelscope.cn/models/yuxuan6426/wish-llm-train-weights)。

<details><summary>展开一句话 AI Agent 接入与执行提示词</summary>

> 请把 `https://github.com/yuxuan6426/wish-llm-train.git` 克隆到我的固定长期目录（Windows 用 `D:\wish-llm-train`，macOS/Linux 用 `~/wish-llm-train`），先阅读 `docs/SETUP_KEYS.md` 并运行 `python scripts/install_skills.py` 与 `python scripts/wish_probe.py`。如果缺少任意平台环境变量，先停下指引我填好；探测通过后运行 `python scripts/prepare_datasets.py` 和 `python scripts/wish_run.py --all` 完成全量隔离训练，回收权重并确认全部云端实例已停止或销毁。

```bash
git clone https://github.com/yuxuan6426/wish-llm-train.git ~/wish-llm-train
cd ~/wish-llm-train
python scripts/install_skills.py
python scripts/wish_probe.py
```

</details>

## 完整工作流

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-zh-dark.svg">
  <img src="docs/assets/workflow-zh-light.svg" width="100%" alt="三平台严格隔离训练与回收闭环">
</picture>

1. **探测与切分**：`scripts/wish_probe.py` 核验三平台环境变量是否就绪；`scripts/prepare_datasets.py` 从锁定 commit 拉取《世说新语》（MIT）与 `Better-Ruozhiba`（Apache-2.0），按固定种子切出零重叠的训练集、验证集与 15 题盲测集（支持自动回退到个人 Fork 镜像）。
2. **严格隔离实训**：`scripts/wish_run.py` 为每组「平台 × 模型 × 语料」拉起独立作业或独立容器，互不共享显存与缓存，实测跑完 8 次完整作业。
3. **最优回滚与回收销毁**：LoRA 微调在内存中保留最低验证集 Loss 对应的最佳权重再执行同题盲测；全部产物经 SHA-256 回收后自动停止创空间或销毁 GPU 容器，复查 `instances: 0`。

## 三端算力 Skill 与独立仓库

三套可移植技能同时内置在本仓 [skills/](skills/) 目录，并拆分为各自独立的 MIT 开源仓库（其中 `inkstone-compute` 与 `moark-compute` 已收录为 **[生生 · Eve of RSI (ASC 2.0)](https://github.com/yuxuan6426/eve-of-rsi)** [`workspace-showcase`](https://github.com/yuxuan6426/eve-of-rsi/tree/workspace-showcase) 16 细胞参考工作区的跨云算力示范细胞）：

- **modelscope-compute** · 魔搭免费 CPU 创空间 · [独立仓库](https://github.com/yuxuan6426/modelscope-compute) · [产品页](https://yuxuan6426.github.io/modelscope-compute/)  
  纯 Python 标准库无浏览器调度私有 `2vCPU/8GB` 创空间，0 元跑通 Trigram LM 闭环后自动停机。
- **inkstone-compute** · 书生·端砚算力点 · [独立仓库](https://github.com/yuxuan6426/inkstone-compute) · [产品页](https://yuxuan6426.github.io/inkstone-compute/)  
  基于 `discovery-ctl` 与 AK/SK 的批作业封装，内置 `OMP_NUM_THREADS=1` 解决 192 核宿主机线程争抢，20.5 秒从零训完 135K MiniGPT。
- **moark-compute** · 模力方舟沐曦 C550 GPU · [独立仓库](https://github.com/yuxuan6426/moark-compute) · [产品页](https://yuxuan6426.github.io/moark-compute/)  
  默认选用沐曦 C550 16GB 按需容器，通过加密 SSH/SFTP 完成 Qwen2.5-0.5B/1.5B LoRA 微调并在回收后立即销毁容器。

## 8 次隔离实测结果（全部真实跑通）

- **魔搭免费 CPU（2 次，0 元）** · `01-ms-shishuo` / `02-ms-ruozhiba`  
  纯 Python 插值 Trigram LM：验证 BPC 从 `11.23 → 7.86`（《世说新语》）与 `11.36 → 6.84`（弱智吧），云端与本机误差 `0.0`，终态均 `Stopped`。
- **书生·端砚 CPU-4C-16G（2 次，0 积分消耗）** · `03-ink-shishuo` / `04-ink-ruozhiba`  
  135K MiniGPT 从零预训练 240 步：验证困惑度从 `510.0 → 32.5`（−93.6%）与 `502.0 → 83.0`（−83.5%），单次耗时约 `20.5 s`。
- **模力方舟沐曦 C550 16GB（4 次，合计约 1.42 元代金券）** · `05`–`08` 2×2 LoRA  
  `Qwen2.5-0.5B`：《世说新语》PPL `16.74 → 8.65`（−48.3%，F1 `50.9% → 56.9%`），弱智吧 PPL `7.32 → 6.48`（−11.5%，F1 `27.1% → 37.6%`）；`Qwen2.5-1.5B`：《世说新语》PPL `11.38 → 5.61`（−50.7%，F1 `52.2% → 59.9%`），弱智吧 PPL `5.13 → 4.42`（−13.9%，F1 `37.5% → 41.5%`）；4 次均核验 `instances: 0`。

## 开源权重、语料镜像与科研矢量图

- **6 份实训权重（约 197 MB）** · [GitHub Release v1.0.0](https://github.com/yuxuan6426/wish-llm-train/releases/tag/v1.0.0) · [魔搭模型仓](https://www.modelscope.cn/models/yuxuan6426/wish-llm-train-weights)  
  含 2 份 MiniGPT `ckpt.pt`、4 份 Qwen2.5 LoRA `adapter.tar.gz`、`datasets-v1.0.0.tar.gz` 与 `SHA256SUMS.txt`，可用 `scripts/try_weights.py` 本地直接试跑对比。
- **防失效上游语料镜像** · [Classical-Modern (MIT)](https://github.com/yuxuan6426/Classical-Modern) · [Better-Ruozhiba (Apache-2.0)](https://github.com/yuxuan6426/Better-Ruozhiba)  
  主源不可达时由 `scripts/prepare_datasets.py` 自动回退。
- **4 张独立科研矢量图（宋体 + Times New Roman）** · [results/figures/](results/figures/)  
  由 `scripts/generate_figures_matlab.m` 导出纯矢量轮廓 SVG（同时保留纯 Python SVG 脚本 `scripts/generate_figures_svg.py` 供对比复现）。

## 许可协议

代码与技能脚本基于 [MIT License](LICENSE) 开源；两份语料分别沿用原仓 MIT 与 Apache-2.0 协议。

## 致谢

本项目能够以极低成本跑通全链路实测并公开全部实训权重，特别感谢以下算力平台、硬件与上游开源社区的支持：

- **算力平台与优惠券支持**  
  感谢 **[书生·端砚（Intern Discovery）](https://intern-ai.org.cn/)** 提供每月刷新的免费算力点与批作业环境；感谢 **[模力方舟（Moark / Gitee AI）](https://ai.gitee.com/)** 提供按需 GPU 容器平台，并特别致谢 **[沐曦（MetaX）](https://www.metax-tech.com/)** 提供的沐曦 C550 GPU 代金券支持；感谢 **[魔搭社区（ModelScope）](https://www.modelscope.cn/)** 提供免费 CPU 创空间算力与公开模型托管服务。
- **上游开源基座与工具链**  
  感谢通义千问 **[Qwen2.5](https://github.com/QwenLM/Qwen2.5)**（`0.5B` / `1.5B` Instruct）、**[PyTorch](https://pytorch.org/)**、**[Hugging Face Transformers](https://github.com/huggingface/transformers)**、**[PEFT](https://github.com/huggingface/peft)**、**[Accelerate](https://github.com/huggingface/accelerate)**、**[Safetensors](https://github.com/huggingface/safetensors)**、**[ModelScope](https://github.com/modelscope/modelscope)**、**[Paramiko](https://github.com/paramiko/paramiko)**、**[Requests](https://github.com/psf/requests)** 及端砚官方 `discovery-ctl` 客户端。
- **上游开源中文语料**  
  感谢 **[NiuTrans/Classical-Modern](https://github.com/NiuTrans/Classical-Modern)**（《世说新语》古文-白话平行语料，MIT）与 **[FunnySaltyFish/Better-Ruozhiba](https://github.com/FunnySaltyFish/Better-Ruozhiba)**（人工审核弱智吧问答集，Apache-2.0）。

