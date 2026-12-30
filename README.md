<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/cover-zh-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/cover-zh-light.svg" />
    <img alt="wish-llm-train — 一句话把三云免费与低成本小模型训练/LoRA 微调跑成可核验闭环" src="docs/assets/cover-zh-light.svg" width="100%" />
  </picture>
</p>

<p align="center">
  <strong>简体中文</strong> · <a href="README.en.md">English</a> · <a href="https://yuxuan6426.github.io/wish-llm-train/">在线互动产品页</a> · <a href="docs/SETUP_KEYS.md">配 Key 指南</a> · <a href="https://github.com/yuxuan6426/eve-of-rsi">生生 · Eve of RSI (ASC 2.0 v2.2)</a>
</p>

<p align="center">
  <img alt="Release v1.0.0" src="https://img.shields.io/badge/Release-v1.0.0-C2410C?style=flat-square" />
  <img alt="3 Clouds 8 Isolated Runs" src="https://img.shields.io/badge/Verified-3%20Clouds%20%C2%B7%208%20Isolated%20Runs-1E3A5F?style=flat-square" />
  <img alt="6 Open Weights" src="https://img.shields.io/badge/Weights-6%20Open%20Checkpoints-0F172A?style=flat-square" />
  <img alt="MIT License" src="https://img.shields.io/badge/License-MIT-334155?style=flat-square" />
</p>

---

> **「把免费 CPU、月度算力点和临期 GPU 代金券，压缩成发给 AI Agent 的一句话。」**
>
> **很多人领到云端算力额度却一直闲置到过期——真正挡路的从来不是算力，而是开容器、装依赖、切语料、写盲测和半夜防忘关机这些繁琐杂活。**

**`wish-llm-train`** 把魔搭免费 CPU、书生·端砚算力点与模力方舟沐曦 C550 GPU 的完整调度链路封装成一套独立开源工具链：配好环境变量后，一句话让 AI Agent 自动完成「环境探测 → 零重叠数据切分 → 8 次严格隔离实训 → 最低验证 Loss 回滚与同题盲测 → SHA-256 回收并确认云端实例归零」。三套底层技能同步独立开源，其中 `inkstone-compute` 与 `moark-compute` 已收录为 **[生生 · Eve of RSI (ASC 2.0 v2.2)](https://github.com/yuxuan6426/eve-of-rsi)** `workspace-showcase` 跨云算力示范细胞。

## 为什么要用它？你能直接获得的 4 个好处

| 你正在被折磨的问题 | `wish-llm-train` 怎么解决 | 用了之后带来的实际好处 |
| :--- | :--- | :--- |
| **1. 三家云平台控制台各玩各的，切平台重学一遍** | 统一 `wish_probe.py` / `wish_run.py` 编排三套可移植技能，底层细节全由子技能吸收 | **一句话跨三云实训**：同一套语料切分与盲测协议直接横向对比三平台结果 |
| **2. 同一台机器连续跑实验，显存/缓存互相污染** | 为每组「平台 × 模型 × 语料」拉起独立作业或容器，固定随机种子零重叠切分 | **8 次实验 100% 严格隔离**：数据真实可复现，云端与本机误差可量化核验 |
| **3. 训完过拟合或半夜忘关 GPU 把券烧光** | LoRA 内存保留最低验证集 Loss 权重再盲测；回收后自动停空间/删容器并核验 `instances: 0` | **约 1.42 元代金券拿下 4 份 LoRA + 2 份 MiniGPT**：绝不留空转实例 |
| **4. 上游语料断链或拿不到实测权重验证** | 全部 6 份权重（~197 MB）开源在 GitHub Release 与魔搭公开仓，语料自带个人 Fork 回退 | **国内直连免代理复现**：随时用 `scripts/try_weights.py` 本地直接对比效果 |

## AI-Native 一键接入（复制给任意 Coding Agent）

```text
请帮我部署并探测 wish-llm-train（三平台一句话小模型训练与 LoRA 微调工具链）。

【参考来源】
- 仓库主页：https://github.com/yuxuan6426/wish-llm-train
- 配 Key 指南：https://github.com/yuxuan6426/wish-llm-train/blob/main/docs/SETUP_KEYS.md
- 规范文档：https://github.com/yuxuan6426/wish-llm-train/blob/main/WISH_SPEC.md
- 实战复盘：https://letters.yuxuan.wiki/posts/wish-mode-llm-train-three-clouds/

【执行步骤】
1. 将仓库克隆到固定长期目录（Windows 推荐 D:\wish-llm-train，macOS/Linux 推荐 ~/wish-llm-train）。
2. 阅读 docs/SETUP_KEYS.md，执行 `python scripts/install_skills.py` 与 `python scripts/wish_probe.py`。
3. 若缺少任意平台环境变量，立刻停下指引我填好（严禁将密钥写入仓库文件）。
4. 探测通过并获我确认后，运行 `python scripts/prepare_datasets.py` 与 `python scripts/wish_run.py --all`，回收 SHA-256 权重并核验全部云端实例已停止或销毁。
```

## 它是怎么运转的？（三平台隔离实训与回收闭环）

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/workflow-zh-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/workflow-zh-light.svg" />
    <img alt="三平台严格隔离训练与回收闭环" src="docs/assets/workflow-zh-light.svg" width="90%" />
  </picture>
</p>

1. **探测与零重叠切分**：`wish_probe.py` 查三平台凭据，`prepare_datasets.py` 从锁定提交拉取《世说新语》（MIT）与 `Better-Ruozhiba`（Apache-2.0，主源不可达自动回退个人 Fork）切出训练/验证/15 题盲测集。
2. **8 次严格隔离实训**：每组实验独立起停作业或 GPU 容器，零状态共享。
3. **最优回滚与归零销毁**：LoRA 自动回滚至最低验证集 Loss 权重做盲测，全产物 SHA-256 回收后强制停空间/删容器确认 `instances: 0`。

## 8 次隔离实测结果与开源产物

- **魔搭免费 CPU（2 次，0 元）**：插值 Trigram LM 验证 BPC `11.23 → 7.86`（《世说新语》）、`11.36 → 6.84`（弱智吧），云端与本机误差 `0.0`，终态均 `Stopped`。
- **书生·端砚 CPU-4C-16G（2 次，0 积分消耗）**：135K MiniGPT 从零预训练 240 步仅 `20.5 s`，验证 PPL `510.0 → 32.5`（−93.6%）与 `502.0 → 83.0`（−83.5%）。
- **模力方舟沐曦 C550 16GB（4 次，约 1.42 元代金券）**：`Qwen2.5-0.5B`（《世说新语》PPL `16.74 → 8.65`、弱智吧 `7.32 → 6.48`）与 `Qwen2.5-1.5B`（《世说新语》PPL `11.38 → 5.61`、弱智吧 `5.13 → 4.42`），4 次均核验 `instances: 0`。
- **6 份开源权重（~197 MB）**：[GitHub Release v1.0.0](https://github.com/yuxuan6426/wish-llm-train/releases/tag/v1.0.0) · [魔搭免代理公开仓](https://www.modelscope.cn/models/yuxuan6426/wish-llm-train-weights) · 4 张独立科研矢量图见 [results/figures/](results/figures/)。

## 三端算力独立仓库与 ASC 2.0 生态

| 子技能 / 生态 | 平台与亮点 | 仓库与产品页 |
| :--- | :--- | :--- |
| **`modelscope-compute`** | 魔搭免费 `2vCPU/8GB` 创空间，纯 Python 标准库零依赖自动停机 | [仓库](https://github.com/yuxuan6426/modelscope-compute) · [产品页](https://yuxuan6426.github.io/modelscope-compute/) |
| **`inkstone-compute`** | 书生·端砚批作业，`OMP_NUM_THREADS=1` 消除 192 核抖动，20.5s 训完 MiniGPT | [仓库](https://github.com/yuxuan6426/inkstone-compute) · [产品页](https://yuxuan6426.github.io/inkstone-compute/) |
| **`moark-compute`** | 模力方舟默认沐曦 C550 16GB，加密 SSH/SFTP 与训完即毁 `instances: 0` | [仓库](https://github.com/yuxuan6426/moark-compute) · [产品页](https://yuxuan6426.github.io/moark-compute/) |
| **生生 · Eve of RSI** | `inkstone-compute` 与 `moark-compute` 已收录于 ASC 2.0 v2.2 16 细胞参考工作区 | [eve-of-rsi](https://github.com/yuxuan6426/eve-of-rsi) · [workspace-showcase](https://github.com/yuxuan6426/eve-of-rsi/tree/workspace-showcase) |

## 3 分钟亲自上手

```bash
git clone https://github.com/yuxuan6426/wish-llm-train.git ~/wish-llm-train
cd ~/wish-llm-train
python scripts/install_skills.py
python scripts/wish_probe.py
```

## 许可协议与致谢

代码与技能脚本基于 **[MIT License](LICENSE)** 开源；上游语料沿用各自 MIT 与 Apache-2.0 协议（防失效镜像：[Classical-Modern](https://github.com/yuxuan6426/Classical-Modern) · [Better-Ruozhiba](https://github.com/yuxuan6426/Better-Ruozhiba)）。

特别感谢 **[书生·端砚（Intern Discovery）](https://intern-ai.org.cn/)**、**[模力方舟（Moark / Gitee AI）](https://ai.gitee.com/)**、**[沐曦（MetaX）](https://www.metax-tech.com/)** 与 **[魔搭社区（ModelScope）](https://www.modelscope.cn/)** 的算力与代金券支持，以及 **[Qwen2.5](https://github.com/QwenLM/Qwen2.5)**、**[PyTorch](https://pytorch.org/)**、**[Hugging Face Transformers](https://github.com/huggingface/transformers)** / **PEFT** / **Accelerate** / **Safetensors**、**[NiuTrans/Classical-Modern](https://github.com/NiuTrans/Classical-Modern)** 与 **[FunnySaltyFish/Better-Ruozhiba](https://github.com/FunnySaltyFish/Better-Ruozhiba)** 等上游开源社区。
