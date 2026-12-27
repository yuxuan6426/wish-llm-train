---
{"okf_version":"0.3","title":"魔搭创空间操作索引","description":"按作业步骤选读接口与方法。"}
---

# 操作经验

- [本地认证](identity.md)
- [免费 CPU 作业](cpu.md)
- [文件提交](upload.md)
- [结果核验](collect.md)
- [状态与停机](lifecycle.md)
- [xGPU 接入](gpu.md)
- [按需 MCP](mcp.md)

## 官方字段速查

2026-12-27 · [OpenAPI](https://www.modelscope.cn/.well-known/openapi.json) · 1.1.0+master.20261126T093731Z

SHA-256 7beca842016455f49e5659f01211ac5ab8dd78be78c7ebf1b8c487f04612efed

- [获取当前用户信息](get-users-me.md) · GET /users/me
- [获取创空间列表](get-studios.md) · GET /studios
- [创建创空间](post-studios.md) · POST /studios
- [查询可用硬件配置](get-studios-hardware.md) · GET /studios/hardware
- [查询可用 SDK 版本](get-studios-sdk-versions.md) · GET /studios/sdk-versions
- [查询可用基础镜像](get-studios-base-images.md) · GET /studios/base-images
- [获取创空间详情](get-studios-owner-repo_name.md) · GET /studios/{owner}/{repo_name}
- [更新创空间设置](patch-studios-owner-repo_name-settings.md) · PATCH /studios/{owner}/{repo_name}/settings
- [部署创空间](post-studios-owner-repo_name-deploy.md) · POST /studios/{owner}/{repo_name}/deploy
- [停止创空间](post-studios-owner-repo_name-stop.md) · POST /studios/{owner}/{repo_name}/stop
- [获取创空间日志](get-studios-owner-repo_name-logs-log_type.md) · GET /studios/{owner}/{repo_name}/logs/{log_type}