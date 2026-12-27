---
{"type": "reference", "title": "部署创空间"}
---

# 部署创空间

POST https://modelscope.cn/openapi/v1/studios/{owner}/{repo_name}/deploy

## 参数

- owner · path · 必填
- repo_name · path · 必填

## HTTP 200

- success · boolean · 必填
- data · object
- data.status · string · ['Initialized', 'Building', 'BuildFailed', 'Deploying', 'DeployFailed', 'Running', 'Stopping', 'Stopped', 'Duplicating', 'Sleeping']
- data.active_config · object
- data.active_config.hardware · string
- data.active_config.base_image · string
- data.active_config.sdk_type · string · ['gradio', 'streamlit', 'docker', 'static']
- data.active_config.sdk_version · string
- data.created_at · string
- data.error_message · string
- request_id · string · 必填

[字段来源](https://www.modelscope.cn/.well-known/openapi.json) · [索引](index.md)