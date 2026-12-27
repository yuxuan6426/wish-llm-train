---
{"type": "method", "title": "按需 stdio 服务"}
---

# 按需 stdio 服务

将 [mcp.json](../mcp.json) 的 modelscope-gpu 条目合并到宿主的 stdio 配置，按需启动。gpu_check 接受空对象，studio_status、studio_logs 接受 repo 短名。gpu_start、studio_stop 另需 confirm=true 且进程变量 MS_GPU_STUDIO 与 repo 一致。服务随输入流关闭而退出，远端生命周期由 stop 和 status 确认。CPU 作业从 studio.py run 提交。

[索引](index.md)
