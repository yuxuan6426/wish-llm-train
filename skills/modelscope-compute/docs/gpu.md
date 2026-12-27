---
{"type": "method", "title": "xGPU 授权后调度"}
---

# xGPU 授权后调度

[官方资格说明](https://modelscope.cn/posts/1409) 列出 xGPU 使用条件。先执行 check。创空间列表按 hardware_type=xGPU 筛选，硬件查询再按 studio 和 sdk_type 核对精确规格。选择已配置免费 GPU 的本人私有空间，应用内在分配 GPU 的函数中运行 gpu_probe.py，记录设备名、时间与 MS_GPU_RESULT=16777216。该脚本使用 PyTorch 对两个 256 阶全一矩阵做矩阵乘法并求和。

~~~bash
export MS_GPU_STUDIO=你的私有空间短名
ms_studio gpu-start "$MS_GPU_STUDIO" --confirm
ms_studio status "$MS_GPU_STUDIO"
ms_studio logs "$MS_GPU_STUDIO"
ms_studio stop "$MS_GPU_STUDIO" --confirm
ms_studio status "$MS_GPU_STUDIO"
~~~

按需触发应用自身的推理入口，结合本次部署时间核对设备和新日志。GPU 控制流程采用模拟响应验收。首次实机验收应保存本次设备、结果、起止时间和最终状态。

[索引](index.md)
