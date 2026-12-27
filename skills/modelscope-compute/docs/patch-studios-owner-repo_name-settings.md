---
{"type": "reference", "title": "更新创空间设置"}
---

# 更新创空间设置

PATCH https://modelscope.cn/openapi/v1/studios/{owner}/{repo_name}/settings

## 参数

- owner · path · 必填
- repo_name · path · 必填
- display_name · string
- license · string
- visibility · string · ['public', 'protected', 'private']
- private · boolean
- description · string
- cover_image · string
- sdk_type · string · ['gradio', 'streamlit', 'docker', 'static']
- sdk_version · string
- base_image · string
- hardware · string
- oauth_enabled · boolean
- oauth_scope · string
- oauth_token_expire_time · integer · [1, 2, 3, 4, 5, 6]
- oauth_callback_urls · array
- oauth_homepage_url · string

## HTTP 200

- success · boolean · 必填
- data · object
- data.id · string
- data.repo_name · string
- data.display_name · string
- data.owner · string
- data.description · string
- data.cover_image · string
- data.likes · integer
- data.view_count · integer
- data.tags · array
- data.visibility · string · ['public', 'protected', 'private']
- data.private · boolean
- data.last_modified · string
- data.sdk_type · string · ['gradio', 'streamlit', 'docker', 'static']
- data.sdk_version · string
- data.hardware · string
- data.base_image · string
- data.license · string
- data.host · string
- data.mcp_support · boolean
- data.oauth_enabled · boolean
- data.oauth_scope · string
- data.oauth_token_expire_time · integer · [1, 2, 3, 4, 5, 6]
- data.oauth_callback_urls · array
- data.oauth_homepage_url · string
- data.runtime · object
- data.runtime.status · string · ['Initialized', 'Building', 'BuildFailed', 'Deploying', 'DeployFailed', 'Running', 'Stopping', 'Stopped', 'Duplicating', 'Sleeping']
- data.runtime.active_config · object
- data.runtime.active_config.hardware · string
- data.runtime.active_config.base_image · string
- data.runtime.active_config.sdk_type · string · ['gradio', 'streamlit', 'docker', 'static']
- data.runtime.active_config.sdk_version · string
- data.runtime.created_at · string
- data.runtime.error_message · string
- request_id · string · 必填

[字段来源](https://www.modelscope.cn/.well-known/openapi.json) · [索引](index.md)