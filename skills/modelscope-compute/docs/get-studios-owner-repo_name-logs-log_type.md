---
{"type": "reference", "title": "获取创空间日志"}
---

# 获取创空间日志

GET https://modelscope.cn/openapi/v1/studios/{owner}/{repo_name}/logs/{log_type}

## 参数

- owner · path · 必填
- repo_name · path · 必填
- log_type · path · 必填
- page_num · query
- page_size · query
- keyword · query
- start_timestamp · query
- end_timestamp · query

## HTTP 200

- success · boolean · 必填
- data · object
- data.logs · array
- data.page_num · integer
- data.page_size · integer
- data.total_count · integer
- data.total_page_num · integer
- request_id · string · 必填

[字段来源](https://www.modelscope.cn/.well-known/openapi.json) · [索引](index.md)