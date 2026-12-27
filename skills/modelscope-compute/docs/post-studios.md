---
{"type": "reference", "title": "创建创空间"}
---

# 创建创空间

POST https://modelscope.cn/openapi/v1/studios

## 参数

- repo_name · string · 必填
- owner · string · 必填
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
- data.url · string
- request_id · string · 必填

[字段来源](https://www.modelscope.cn/.well-known/openapi.json) · [索引](index.md)