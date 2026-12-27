---
{"type": "reference", "title": "查询可用 SDK 版本"}
---

# 查询可用 SDK 版本

GET https://modelscope.cn/openapi/v1/studios/sdk-versions

## 参数

- sdk_type · query

## HTTP 200

- success · boolean · 必填
- data · object
- data.sdk_versions · array
- data.sdk_versions[].sdk_type · string · 必填
- data.sdk_versions[].tag · string · 必填
- data.sdk_versions[].version · string · 必填
- data.total_count · integer
- request_id · string · 必填

[字段来源](https://www.modelscope.cn/.well-known/openapi.json) · [索引](index.md)