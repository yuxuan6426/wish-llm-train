# Wish-Mode LLM Training Specification (`wish.json`)

「许愿模式」的核心设计是将用户的**一句自然语言训练诉求**编译为确定、可校验、全隔离的 JSON 任务契约 `wish.json`，随后由三端调度器自动拉起隔离算力、执行训练/微调、跑完前后盲测并回收验证回执与停机销毁。

## 1. 自然语言 → `wish.json` 编译映射

| 自然语言要素 | 对应字段 | 示例值 |
| :--- | :--- | :--- |
| 想跑什么算力档位 | `tier` | `modelscope`（0 元免费 CPU）/ `inkstone`（算力点批处理）/ `moark`（沐曦 GPU 代金券） |
| 隔离任务唯一 ID | `run_id` | `moark-qwen15b-shishuo` |
| 目标开源小众中文语料 | `corpus` | `shishuo`（《世说新语》MIT）/ `ruozhiba`（`Better-Ruozhiba` Apache-2.0） |
| 目标模型底座（GPU 档） | `base_model` | `Qwen/Qwen2.5-0.5B-Instruct` / `Qwen/Qwen2.5-1.5B-Instruct` |
| 训练超参 | `epochs`, `lr`, `lora_r`, `steps` | LoRA 默认 `epochs=3, lr=2e-4, lora_r=16`；MiniGPT 默认 `steps=1200` |

## 2. 严格隔离原则

- **不同基座、不同语料严禁复用同一容器或输出目录**：每个 `wish.json` 对应独立 `stage/<run_id>/`、独立云端容器/创空间/云盘目录与独立 `runs/<run_id>/`。
- **回执与停机闭环**：
  - `modelscope`：校验 `receipt.json` 的 `sha256`、`final == "Stopped"` 与云端/本机数值误差 `< 1e-6`；
  - `inkstone`：校验云盘 `hashes.json` 全一致并记录实际设备与 `used_points`；
  - `moark`：校验 `verified.json` 全部回传文件 SHA-256 与 `adapter.tar.gz` 完整性，容器成功后自动关机销毁，复核 `moark.py list` 返回 `instances 0`。
