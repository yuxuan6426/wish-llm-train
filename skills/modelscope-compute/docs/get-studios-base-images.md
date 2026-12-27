---
{"type": "reference", "title": "查询可用基础镜像"}
---

# 查询可用基础镜像

GET https://modelscope.cn/openapi/v1/studios/base-images

## 参数

使用路径和认证头。

## HTTP 200

- success · boolean · 必填
- data · object
- data.base_images · array
- data.base_images[].name · string
- data.base_images[].tag · string
- request_id · string · 必填

[字段来源](https://www.modelscope.cn/.well-known/openapi.json) · [索引](index.md)