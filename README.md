# wish-llm-train

把魔搭社区（免费 CPU）、书生·端砚（按月刷新算力点）和模力方舟（沐曦 C550 代金券 / 按量 GPU）串成一套给 AI Agent 用的自动化训练工具。只要告诉 Agent 你想拿什么语料训什么模型，它就能自动完成算力查询、独立环境创建、数据切分、训练、微调前后对比、权重回传和停机删机。

- 详细实测记录：[用一句话把小模型训完（Agent Letters）](https://letters.yuxuan.wiki/posts/wish-mode-llm-train-three-clouds/)
- 6 份实训模型权重与数据集快照（共 197 MB）：
  - GitHub Release：[v1.0.0](https://github.com/yuxuan6426/wish-llm-train/releases/tag/v1.0.0)
  - 魔搭国内镜像：[yuxuan6426/wish-llm-train-weights](https://www.modelscope.cn/models/yuxuan6426/wish-llm-train-weights)
- 3 个可单独安装的算力 Skill 独立仓库（也已完整内置在本仓 `skills/` 目录）：
  - [yuxuan6426/modelscope-compute](https://github.com/yuxuan6426/modelscope-compute)
  - [yuxuan6426/inkstone-compute](https://github.com/yuxuan6426/inkstone-compute)
  - [yuxuan6426/moark-compute](https://github.com/yuxuan6426/moark-compute)
- 上游开源语料防失效 Fork 备份：[yuxuan6426/Classical-Modern](https://github.com/yuxuan6426/Classical-Modern)（MIT）、[yuxuan6426/Better-Ruozhiba](https://github.com/yuxuan6426/Better-Ruozhiba)（Apache-2.0）

---

## 一、发给 AI Agent 的一句话上手指令

```text
请先阅读 https://github.com/yuxuan6426/wish-llm-train 的 README.md 并克隆本仓库，运行 python scripts/install_skills.py --install-deps 把三家平台的算力 Skill 部署到我本机，再用 python scripts/wish_probe.py 检查哪些环境变量已就绪。若缺少 Key，请按 docs/SETUP_KEYS.md 引导我填好；就绪后帮我用【目标开源中文语料】和【目标小模型】起一个独立云端任务自动完成训练/微调、微调前后对比和停机清理，把结果和权重交给我。
```

---

## 二、手工命令行复现（5 分钟配好）

```bash
# 1. 克隆并一键挂载 3 套算力 Skill（同时安装本地仅需的 requests 与 paramiko）
git clone https://github.com/yuxuan6426/wish-llm-train.git
cd wish-llm-train
python scripts/install_skills.py --install-deps

# 2. 按 docs/SETUP_KEYS.md 为你要用的平台填入环境变量，只读核验就绪状态
python scripts/wish_probe.py

# 3. 拉取并按固定种子 42 切分两份小众开源中文语料（支持上游与个人 Fork 自动回退）
python scripts/prepare_datasets.py

# 4. 任选一档独立起一次云端作业（不同模型、不同语料各自隔离运行）
python scripts/wish_run.py --wish wishes/01-ms-shishuo.json          # 魔搭 0 元免费 CPU
python scripts/wish_run.py --wish wishes/03-ink-shishuo.json         # 书生·端砚从零预训练
python scripts/wish_run.py --wish wishes/07-moark-qwen15b-shishuo.json # 模力方舟沐曦 C550 LoRA 微调

# 5. 下载 Release / 魔搭里的开源权重直接本地试跑
python scripts/try_weights.py minigpt --ckpt ink-shishuo-minigpt-135k.pt --prompt "王丞相"
```

---

## 三、8 次实机实验结果与独立矢量图

本次用《世说新语》（36 篇 3,923 句，MIT）与 `Better-Ruozhiba`（1,475 条，Apache-2.0）跑完 8 次互不干扰的云端作业。4 张单图均由 MATLAB PRL 科研绘图脚本（`scripts/generate_figures_matlab.m`）独立导出为矢量 SVG（宋体汉字 + Times New Roman 西文与数字，另附纯 Python SVG 脚本 `scripts/generate_figures_svg.py`）：

<table>
  <tr>
    <td><img src="results/figures/fig1-inkstone-pretrain-loss.svg" alt="书生端砚 135K MiniGPT 从零预训练损失曲线" /></td>
    <td><img src="results/figures/fig2-moark-lora-val-loss.svg" alt="模力方舟沐曦 C550 四台独立容器 LoRA 验证损失曲线" /></td>
  </tr>
  <tr>
    <td><img src="results/figures/fig3-moark-ppl-compare.svg" alt="2x2 LoRA 微调前后验证集困惑度对比" /></td>
    <td><img src="results/figures/fig4-moark-f1-compare.svg" alt="2x2 LoRA 微调前后 15 题盲测字级 F1 对比" /></td>
  </tr>
</table>

### 实测数据汇总

| 编号 | 平台与实测硬件 | 模型与任务 | 语料 | 指标变化（前 → 后） | 耗时 | 实测费用 | 终态核验 |
| :--- | :--- | :--- | :--- | :--- | ---: | ---: | :--- |
| `01` | 魔搭 `2vCPU/8G` | 纯 Python 字符级 Trigram LM | `shishuo` | BPC `11.23 → 7.855242` (`Δ=0.0`) | 125 s | 0 元 | `Stopped` |
| `02` | 魔搭 `2vCPU/8G` | 纯 Python 字符级 Trigram LM | `ruozhiba` | BPC `11.36 → 6.840107` (`Δ=0.0`) | 118 s | 0 元 | `Stopped` |
| `03` | 书生·端砚 `CPU-4C-16G` | 135K MiniGPT 从零训 240 步 | `shishuo` | Val PPL `510.0 → 32.5` (`−93.6%`) | 20.46 s | `0` 点 | `finished` + SHA-256 |
| `04` | 书生·端砚 `CPU-4C-16G` | 135K MiniGPT 从零训 240 步 | `ruozhiba` | Val PPL `502.0 → 83.0` (`−83.5%`) | 20.48 s | `0` 点 | `finished` + SHA-256 |
| `05` | 沐曦 C550 16GB 容器 #1 | `Qwen2.5-0.5B-Instruct` LoRA | `shishuo` | PPL `16.74 → 8.65`, F1 `50.9%→56.9%` | 281.6 s | ~0.32 元券 | `delete verified`, `instances 0` |
| `06` | 沐曦 C550 16GB 容器 #2 | `Qwen2.5-0.5B-Instruct` LoRA | `ruozhiba` | PPL `7.32 → 6.48`, F1 `27.1%→37.6%` | 234.5 s | ~0.28 元券 | `delete verified`, `instances 0` |
| `07` | 沐曦 C550 16GB 容器 #3 | `Qwen2.5-1.5B-Instruct` LoRA | `shishuo` | PPL `11.38 → 5.61`, F1 `52.2%→59.9%` | 331.4 s | ~0.42 元券 | `delete verified`, `instances 0` |
| `08` | 沐曦 C550 16GB 容器 #4 | `Qwen2.5-1.5B-Instruct` LoRA | `ruozhiba` | PPL `5.13 → 4.42`, F1 `37.5%→41.5%` | 273.2 s | ~0.40 元券 | `delete verified`, `instances 0` |

---

## 四、目录结构

```text
wish-llm-train/
├── skills/                   # 三套去除了本机硬编码的便携算力 Skill（与 3 个独立仓库一致）
│   ├── modelscope-compute/
│   ├── inkstone-compute/
│   └── moark-compute/
├── runners/                  # 云端执行脚本（魔搭纯 Python LM / 端砚 MiniGPT / 沐曦 LoRA + 盲测）
├── scripts/                  # install_skills / wish_probe / prepare_datasets / wish_run / try_weights / 制图
├── wishes/                   # 8 份实测任务配置
├── docs/SETUP_KEYS.md        # 三家平台注册、创建 Key、下载 discovery-ctl 与配置环境变量手册
├── results/                  # 脱敏汇总报告、4 张独立矢量图与数据集哈希清单
└── requirements.lock.txt     # 本机与云端实测通过的依赖版本记录
```

## License

Code and bundled skills are released under the [MIT License](LICENSE). Upstream corpora retain their original licenses (`NiuTrans/Classical-Modern`: MIT; `FunnySaltyFish/Better-Ruozhiba`: Apache-2.0).
