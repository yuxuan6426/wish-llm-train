---
{"type": "method", "title": "按作业编号核对结果"}
---

# 按作业编号核对结果

每次先把仓库名、随机编号和文件摘要写入 receipt.json。读取 [运行日志](get-studios-owner-repo_name-logs-log_type.md) 的 run 第一页，匹配本次编号和数值。将 result 与独立计算比对，核对 final 为 Stopped。使用新的输出目录保存下一次回执。样例的独立检验为 10×11×21÷6=385。

[索引](index.md)
