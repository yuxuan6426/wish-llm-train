---
{"type": "method", "title": "免费 CPU 作业契约"}
---

# 免费 CPU 作业契约

选择 [硬件列表](get-studios-hardware.md) 返回的 free、支持 Docker 的 platform/2v-cpu-8g-mem。提交 [私有空间](post-studios.md)，回读私有性和硬件。样例运行环境为 Python 3.11 标准库。task.py 从当前目录读取 input.json，用 print 输出单行 MS_CPU_RESULT=385 形式的十进制数。默认输入为 1 到 10，求平方和。脚本需可重复运行，限时 180 秒，保持标准输出简短。runner.py 在 7860 端口处理健康检查，并用独立线程执行计算。

[索引](index.md)
