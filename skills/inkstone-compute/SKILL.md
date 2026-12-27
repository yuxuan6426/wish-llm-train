---
name: inkstone-compute
description: "书生·端砚（Intern Discovery）算力批处理调度。通过环境变量 DISCOVERY_ACCESS_KEY / DISCOVERY_SECRET_KEY 与官方 discovery-ctl 管理云盘、提交训练、轮询状态、拉取日志与回传结果。"
---

# 书生·端砚批处理训练 Skill

纯 Python 3.10+ 标准库封装，调用官方 `discovery-ctl` CLI（v1.3.0）。

## 环境变量与客户端准备

1. 在 [书生·端砚 AK/SK 页面](https://discovery.intern-ai.org.cn/docs/userCenter/aksk) 创建密钥，写入环境变量 `DISCOVERY_ACCESS_KEY` 与 `DISCOVERY_SECRET_KEY`。
2. 从平台「数据集详情 → CLI 使用」页下载官方 `discovery-ctl` 客户端，放入系统 `PATH` 或设置 `DISCOVERY_CTL_PATH` 指向该可执行文件。

## 常用命令

```bash
# 1. 首次认证（凭据缓存到本机用户目录，不写入项目）
python -B -X utf8 ink.py auth

# 2. 只读查询云盘余量与实时可用资源/镜像 ID
python -B -X utf8 ink.py info
python -B -X utf8 ink.py resources

# 3. 上传目录、提交批处理训练、等待结束、取日志与回传产物
python -B -X utf8 ink.py put my-job-dir
python -B -X utf8 ink.py submit my-job-dir 11 13 600 "OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python -Bu train.py"
python -B -X utf8 ink.py wait <job_id> 900
python -B -X utf8 ink.py log <job_id>
python -B -X utf8 ink.py get /my-job-dir result-dir
```

## 实测避坑提示

- 多核物理宿主机上的 `CPU-4C-16G` 容器若不限制 OpenMP 线程数会触发严重 futex 竞争，在启动命令前加上 `OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1` 可提速百倍。
- 排队和运行态不建议直接调用 `log`，待 `wait` 抵达 `finished` / `failed` / `stopped` 后再统一拉取日志。
