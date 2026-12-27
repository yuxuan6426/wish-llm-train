---
name: moark-compute
description: "模力方舟（Moark）无浏览器按量 GPU 容器调度。通过环境变量 MOARK_API_KEY 查询算力规格与镜像、创建临时容器、SSH 执行与 SFTP 校验回传，完成后自动关机销毁。"
---

# 模力方舟按量 GPU 容器调度 Skill

支持 Windows / Linux / macOS，本地仅需 `requests` 与 `paramiko`。

## 环境准备

```bash
pip install -r requirements.txt
```

在 [模力方舟访问令牌页](https://moark.com/docs/openapi/v1) 创建含算力权限的密钥并写入环境变量 `MOARK_API_KEY`。

## 常用命令

```bash
# 1. 只读查询实时算力型号、镜像与当前活跃实例
python -B -X utf8 moark.py specs
python -B -X utf8 moark.py images --zone metax --model 25
python -B -X utf8 moark.py list

# 2. 一次性隔离作业（建机 -> SFTP 上传校验 -> SSH 执行 -> 拉回指定文件并核验 SHA-256 -> 自动关机销毁）
python -B -X utf8 moark.py run \
  --zone metax --model 25 --vram 16 --max-rate 2.5 \
  --src stage_dir \
  --cmd "python3 -u train.py 2>&1 | tee train.log" \
  --fetch train.log metrics.json adapter.tar.gz \
  --out result_dir --timeout 1800

# 3. 异常排查后手动停机/销毁
python -B -X utf8 moark.py stop <instance_id>
python -B -X utf8 moark.py delete <instance_id> --confirmed
```

## 计费与安全约束

- 按量容器开机按分钟计费，创建时预冻结 1 小时额度；禁止在断网或异常中断后未先查 `moark.py list` 就重复创建。
- `metax` 曦云 C550 16GB 切分卡建议使用默认 PyTorch (`maca-pytorch`) 镜像；严禁将 `MOARK_API_KEY` 传入云端容器。
