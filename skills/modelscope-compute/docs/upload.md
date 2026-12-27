---
{"type": "method", "title": "私有仓库文件提交"}
---

# 私有仓库文件提交

参考 [ModelScope Hub SDK](https://pypi.org/project/modelscope-hub/0.7.3/) 的 create_commit。POST /api/v1/repos/studios/{owner}/{repo}/commit/master，在内存中将当前令牌同时用于 Bearer 和 m_session_id。actions 各项含 action=create、path、type=normal、size、sha256 空字符串、encoding=base64 和 content。size 取原始字节数。一次提交 Dockerfile、runner.py、task.py、input.json、nonce，总量小于 1 MiB。核对 Success，再回读状态。

[索引](index.md)
