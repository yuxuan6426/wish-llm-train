---
{"type": "reference", "title": "获取创空间列表"}
---

# 获取创空间列表

GET https://modelscope.cn/openapi/v1/studios

## 参数

- search · query
- owner · query
- sort · query
- page_number · query
- page_size · query
- status · query
- mcp_support · query
- hardware_type · query

## HTTP 200

- studios · array · 必填
- studios[].id · string
- studios[].repo_name · string
- studios[].display_name · string
- studios[].owner · string
- studios[].description · string
- studios[].cover_image · string
- studios[].likes · integer
- studios[].view_count · integer
- studios[].tags · array
- studios[].visibility · string · ['public', 'protected', 'private']
- studios[].private · boolean
- studios[].last_modified · string
- studios[].sdk_type · string · ['gradio', 'streamlit', 'docker', 'static']
- studios[].sdk_version · string
- studios[].hardware · string
- studios[].base_image · string
- studios[].license · string
- studios[].host · string
- studios[].mcp_support · boolean
- studios[].oauth_enabled · boolean
- studios[].oauth_scope · string
- studios[].oauth_token_expire_time · integer · [1, 2, 3, 4, 5, 6]
- studios[].oauth_callback_urls · array
- studios[].oauth_homepage_url · string
- studios[].runtime · object
- studios[].runtime.status · string · ['Initialized', 'Building', 'BuildFailed', 'Deploying', 'DeployFailed', 'Running', 'Stopping', 'Stopped', 'Duplicating', 'Sleeping']
- studios[].runtime.active_config · object
- studios[].runtime.active_config.hardware · string
- studios[].runtime.active_config.base_image · string
- studios[].runtime.active_config.sdk_type · string · ['gradio', 'streamlit', 'docker', 'static']
- studios[].runtime.active_config.sdk_version · string
- studios[].runtime.created_at · string
- studios[].runtime.error_message · string
- total_count · integer · 必填
- page_number · integer · 必填
- page_size · integer · 必填

[字段来源](https://www.modelscope.cn/.well-known/openapi.json) · [索引](index.md)