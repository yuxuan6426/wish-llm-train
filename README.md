# wish-llm-train · 许愿模式小大模型自动化训练与微调工具链

用一句自然语言描述你的训练目标（语料、底座、预算档位），由 AI Agent 编译为确定性 `wish.json` 契约，自动完成**三端云算力探测、严格隔离的云端从零预训练 / LoRA 微调、微调前后同题盲测对照、SHA-256 产物回传与容器自动停机销毁**。

配套深度解读与 AI Agent 一句话接入指南见 Agent Letters 文章：[许愿模式训练小大模型](https://letters.yuxuan.wiki/posts/wish-mode-llm-train-three-clouds/)。

---

## 一、三档云端算力梯队（按手头资源自由选型）

| 档位 | 平台 | 计费方式 | 适合任务 | 隔离与回收机制 |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 1** | 魔搭社区 Studio (`modelscope-compute`) | **0 元免费** (`platform/2v-cpu-8g-mem`) | 零依赖纯 Python 字符级统计语言模型训练与基线困惑度验证 | 每次新建独立私有 Studio，完结自动停机并校对 `receipt.json` |
| **Tier 2** | 书生·端砚 (`inkstone-compute`) | **按月刷新算力点** (`CPU-4C-16G` / 授权加速器) | 原生 PyTorch 迷你因果 Transformer（135K 参数）**从零预训练** | 每次上传独立云盘目录，回收 `ckpt.pt` / `loss_curve.json` / `samples.json` 与 `hashes.json` |
| **Tier 3** | 模力方舟 (`moark-compute`) | **沐曦代金券 / 按量** (`MetaX C550 16GB`, 2.5 元/时) | 开源中文小大模型（`Qwen2.5-0.5B` / `1.5B`）**2×2 隔离 LoRA 微调 + 盲测** | 不同基座×不同语料各自独立建机，校验 `verified.json` 与 `adapter.tar.gz` 后自动关机销毁 |

---

## 二、小众开源中文语料与 8 次全隔离实机结果

两份语料协议清晰、风格辨识度极高，通过 `scripts/prepare_datasets.py` 固定随机种子 `42` 切分，严格保证 `train / val / test` 零重叠（详见 `data/processed/manifest.json`）：

- **`shishuo`**：[NiuTrans/Classical-Modern](https://github.com/NiuTrans/Classical-Modern)（MIT）下的《世说新语》36 篇（3,923 条古文-白话平行句对；SFT 切分 1,600 训练 / 150 验证 / 15 独立盲测）。
- **`ruozhiba`**：[FunnySaltyFish/Better-Ruozhiba](https://github.com/FunnySaltyFish/Better-Ruozhiba)（Apache-2.0）人工逐条审核脑洞 QA（1,475 条；SFT 切分 1,310 训练 / 150 验证 / 15 独立盲测）。

### 1. Loss 收敛曲线与 2×2 隔离 LoRA 盲测对比

![三平台训练与验证 Loss 曲线](results/wish-llm-loss-curves.png)

![2x2 隔离 LoRA 困惑度与盲测 F1 对比](results/wish-llm-eval-matrix.png)

### 2. 全量 8 次隔离作业实测总表

#### Tier 1 · 魔搭免费 CPU 创空间（0 元，零外部依赖）

| Run ID | 语料 | 硬件 | 均匀基线 BPC | 云端/本机 Val BPC | Val PPL | 费用 | 终态 |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| `01-ms-shishuo` | `shishuo` | `platform/2v-cpu-8g-mem` | 11.2264 | `7.855242` (`Δ=0.0`) | 231.56 | 0 元 | `Stopped` |
| `02-ms-ruozhiba` | `ruozhiba` | `platform/2v-cpu-8g-mem` | 11.3630 | `6.840107` (`Δ=0.0`) | 114.57 | 0 元 | `Stopped` |

#### Tier 2 · 书生·端砚批处理（PyTorch 135K MiniGPT 从零预训练）

| Run ID | 语料 | 实际硬件 | 参数量 | 步数 | 初始 Val Loss / PPL | 终态 Val Loss / PPL | 训练耗时 | 消耗算力点 |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `03-ink-shishuo` | `shishuo` | `CPU-4C-16G` (`threads=1`) | 134,912 | 240 | 6.234 / 510.0 | **3.480 / 32.5 (-93.6%)** | 20.46 s | 0 |
| `04-ink-ruozhiba` | `ruozhiba` | `CPU-4C-16G` (`threads=1`) | 134,912 | 240 | 6.219 / 502.0 | **4.418 / 83.0 (-83.5%)** | 20.48 s | 0 |

#### Tier 3 · 模力方舟沐曦 C550 16GB（2×2 全隔离 LoRA 微调矩阵，4 台独立容器总计估算约 1.42 元代金券）

| Run ID | 底座 | 语料 | 峰值显存 | Val Loss（前→后） | Val PPL（前→后 / 降幅） | 15 题盲测 F1 | 训练耗时 | 估算券费 |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `05-moark-qwen05b-shishuo` | `Qwen2.5-0.5B-Instruct` | `shishuo` | 3.51 GB | 2.818 → 2.158 | 16.74 → 8.65 (**-48.3%**) | 50.9% → **56.9%** | 281.6 s | 0.32 元 |
| `06-moark-qwen05b-ruozhiba` | `Qwen2.5-0.5B-Instruct` | `ruozhiba` | 3.85 GB | 1.991 → 1.869 | 7.32 → 6.48 (**-11.5%**) | 27.1% → **37.6%** | 234.5 s | 0.28 元 |
| `07-moark-qwen15b-shishuo` | `Qwen2.5-1.5B-Instruct` | `shishuo` | 5.64 GB | 2.431 → 1.724 | 11.38 → 5.61 (**-50.7%**) | 52.2% → **59.9%** | 331.4 s | 0.42 元 |
| `08-moark-qwen15b-ruozhiba` | `Qwen2.5-1.5B-Instruct` | `ruozhiba` | 6.00 GB | 1.636 → 1.486 | 5.13 → 4.42 (**-13.9%**) | 37.5% → **41.5%** | 273.2 s | 0.40 元 |

---

## 三、快速上手与「许愿模式」用法

### 给 AI Agent 的一句话许愿指令

详见 [AGENT_PROMPT.md](AGENT_PROMPT.md) 与 [WISH_SPEC.md](WISH_SPEC.md)：

```text
请先阅读 https://github.com/yuxuan6426/wish-llm-train 的 README.md 与 WISH_SPEC.md，调用 scripts/wish_probe.py 只读探测我本机可用的魔搭、书生·端砚和模力方舟算力，然后帮我用【目标开源小众中文语料】与【目标小模型】生成一个独立的 wish.json，在完全隔离的云端容器/任务中自动完成训练或 LoRA 微调、微调前后同题盲测对比、权重与指标回传及停机清理，最后把对比报告交给我。
```

### 命令行复现

```bash
# 1. 下载并按固定种子切分两份开源小众中文语料（通过 pinned raw 规避 Windows 非法路径）
python scripts/prepare_datasets.py

# 2. 只读探测本机三平台算力（不创建实例、不扣费）
python scripts/wish_probe.py --out results/probe_snapshot.json

# 3. 任选一档独立执行一个隔离许愿作业
python scripts/wish_run.py --wish wishes/01-ms-shishuo.json
python scripts/wish_run.py --wish wishes/03-ink-shishuo.json
python scripts/wish_run.py --wish wishes/07-moark-qwen15b-shishuo.json

# 4. 汇总所有已完成作业的指标、对照样例与高清曲线图
python scripts/aggregate_report.py
```

---

## 四、实机验证沉淀的关键工程要点

1. **书生·端砚多核宿主机 CPU 容器必设 `OMP_NUM_THREADS=1`**：在 192 核物理宿主机的 `CPU-4C-16G` cgroup 容器中，默认 OpenMP 线程数会触发严重 futex 锁竞争；前置 `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1` 并对 Weight-Tying 权重做 GPT-2 标准 `N(0, 0.02)` 初始化后，240 步迷你中文 GPT 从零训练仅耗时 **20.5 秒**。
2. **模力方舟沐曦 C550 16GB vGPU 镜像选择**：`metax` 16GB 切分卡选用默认 `maca-pytorch` 镜像（`torch 2.10.0+metax`、`bfloat16`）并在容器内按需通过国内镜像源补齐 `transformers/peft/modelscope`，单次完整拉模、微调、盲测与回传仅需 6–10 分钟。
3. **小众小语料 LoRA 最佳泛化拐点在 Epoch 1.0–2.0**：1,300–1,600 条语料在 3 个 Epoch 末期会出现验证 Loss 回升，`runners/moark_lora_sft.py` 内置按验证集最低 Loss 自动在内存留存并回滚最佳 LoRA 权重，避免过拟合污染最终盲测与导出适配器。

---

## License

Code and scripts are released under the [MIT License](LICENSE). Upstream corpora retain their respective open-source licenses (`NiuTrans/Classical-Modern`: MIT; `FunnySaltyFish/Better-Ruozhiba`: Apache-2.0).
