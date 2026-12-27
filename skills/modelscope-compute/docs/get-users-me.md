---
{"type": "reference", "title": "获取当前用户信息"}
---

# 获取当前用户信息

GET https://modelscope.cn/openapi/v1/users/me

## 参数

使用路径和认证头。

## HTTP 200

- success · boolean · 必填
- data · object
- data.username · string · 必填
- data.nickname · string
- data.description · string
- data.avatar_url · string
- data.email · string
- request_id · string · 必填

[字段来源](https://www.modelscope.cn/.well-known/openapi.json) · [索引](index.md)