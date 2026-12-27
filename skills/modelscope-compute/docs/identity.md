---
{"type": "method", "title": "Windows 凭据与身份"}
---

# Windows 凭据与身份

先读进程 MODELSCOPE_API_TOKEN，再读当前 Windows 用户 Environment。旧宿主可以直接复用新增的用户变量。请求只发给 modelscope.cn，认证在本机内存完成。OpenAPI 使用 Bearer，通过 [users/me](get-users-me.md) 取 username 作为 owner。配置文件和远端作业仅保留非敏感参数。账号持有的硬件资格以实时查询为准。

[索引](index.md)
