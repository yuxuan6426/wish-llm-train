---
name: modelscope-compute
description: "魔搭社区（ModelScope）免费私有创空间远程调度。通过环境变量 MODELSCOPE_API_TOKEN 查询实时免费硬件、提交零依赖 Python 作业、回收数值结果并自动停机。"
---

# 魔搭社区免费创空间调度 Skill

纯 Python 3.10+ 标准库，无需安装第三方包。

## 环境变量准备

在 [魔搭社区访问令牌页](https://www.modelscope.cn/my/myaccesstoken) 新建令牌并写入环境变量 `MODELSCOPE_API_TOKEN`。

## 常用命令

```bash
# 1. 只读检查当前账号可用的免费硬件与 xGPU 数量
python -B -X utf8 studio.py check

# 2. 创建独立私有免费 CPU Studio，执行脚本并在拿到结果后自动停机
python -B -X utf8 studio.py run --script task.py --data input.json --out work/ms-job-01

# 3. 排查或手动操作已有私有空间
python -B -X utf8 studio.py status <repo_name>
python -B -X utf8 studio.py logs <repo_name>
python -B -X utf8 studio.py stop <repo_name> --confirm
```

## 约束说明

- 免费 Studio 基于 `python:3.11-slim`，上传总载荷需小于 `1 MiB`，单次运行超时 `180s`，适合零依赖数值/统计任务。
- 脚本需在标准输出打印 `MS_CPU_RESULT=<数字>`，结束后自动校验 `receipt.json` 中的 `sha256` 与 `final == "Stopped"`。
- 魔搭免费 Notebook 按平台规则留在官方网页内交互使用，不通过脚本挂作远程执行器。
