# 给 AI Agent 的「许愿模式」模型训练与微调接入提示词

## 一句话许愿版（直接复制发给任意带终端能力的 AI Agent）

```text
请先阅读 https://github.com/yuxuan6426/wish-llm-train 的 README.md 与 WISH_SPEC.md，调用 scripts/wish_probe.py 只读探测我本机可用的魔搭、书生·端砚和模力方舟算力，然后帮我用【在此替换你的小众开源中文语料，例如《世说新语》或 Better-Ruozhiba】与【目标小模型，例如 Qwen2.5-1.5B-Instruct】生成一个独立的 wish.json，在完全隔离的云端容器/任务中自动完成训练或 LoRA 微调、微调前后同题盲测对比、权重与指标回传及停机清理，最后把对比报告交给我。
```

## 分步复用清单

1. 克隆仓库并准备语料：`python scripts/prepare_datasets.py`
2. 只读探测本机三端可用算力：`python scripts/wish_probe.py`
3. 按需执行单个隔离许愿作业：
   - 0 元免费 CPU（魔搭）：`python scripts/wish_run.py --wish wishes/01-ms-shishuo.json`
   - 算力点从零预训练（书生·端砚）：`python scripts/wish_run.py --wish wishes/03-ink-shishuo.json`
   - 沐曦代金券 LoRA 微调（模力方舟）：`python scripts/wish_run.py --wish wishes/05-moark-qwen05b-shishuo.json`
4. 汇总所有已完成作业并生成对比报告与图表：`python scripts/aggregate_report.py`
