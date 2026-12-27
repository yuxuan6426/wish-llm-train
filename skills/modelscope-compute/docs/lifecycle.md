---
{"type": "method", "title": "部署与停机"}
---

# 部署与停机

提交前记录私有仓库短名。仅在 Initialized 时调用 [deploy](post-studios-owner-repo_name-deploy.md)，跟踪 Building、Deploying、Running。取得结果后调用 [stop](post-studios-owner-repo_name-stop.md)，从 [详情](get-studios-owner-repo_name.md) 复查 Stopped。中断后使用 status 和 logs 核对本次 repo。Git Bash 手动收尾用 MS_GPU_STUDIO=仓库短名 ms_studio stop 仓库短名 --confirm，再用 status 查询。该变量用来限定本次操作的私有仓库。

[索引](index.md)
