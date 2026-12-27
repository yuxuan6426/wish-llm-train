---
{"type": "reference", "title": "查询可用硬件配置"}
---

# 查询可用硬件配置

GET https://modelscope.cn/openapi/v1/studios/hardware

## 参数

- sdk_type · query
- studio · query

## HTTP 200

- success · boolean · 必填
- data · object
- data.hardware · array
- data.hardware[].name · string
- data.hardware[].resource_type · string · ['free', 'paid']
- data.hardware[].instance_type · string
- data.hardware[].cpu · integer
- data.hardware[].gpu · integer
- data.hardware[].memory · integer
- data.hardware[].gpu_type · string
- data.hardware[].gpu_memory · integer
- data.hardware[].supported_sdk_types · array
- data.hardware[].has_stock · boolean
- data.hardware[].stock · integer
- data.hardware[].cost_after_discount · number
- data.hardware[].original_cost · number
- request_id · string · 必填

[字段来源](https://www.modelscope.cn/.well-known/openapi.json) · [索引](index.md)