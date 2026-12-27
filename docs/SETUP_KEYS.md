# 三家平台注册、创建密钥与环境变量配置指南

这套工具链不依赖任何专用图形客户端，也不用把密钥写进代码仓库。三家平台各自独立，你只需要为你打算用的平台配置对应的环境变量即可（哪怕只配其中一家也能跑）。

---

## 一、魔搭社区（ModelScope · 免费 CPU 创空间 + 国内高速拉模）

1. 打开 [魔搭社区官网](https://www.modelscope.cn/) 注册或登录账号。
2. 进入个人中心 → **访问令牌（Access Token）**（`https://www.modelscope.cn/my/myaccesstoken`），新建并复制一条 Token。
3. 写入环境变量 `MODELSCOPE_API_TOKEN`：
   - **Windows（PowerShell，写入当前用户永久生效）**：
     ```powershell
     [Environment]::SetEnvironmentVariable("MODELSCOPE_API_TOKEN", "把你的Token填在这里", "User")
     ```
   - **macOS / Linux（追加到 `~/.zshrc` 或 `~/.bashrc`）**：
     ```bash
     export MODELSCOPE_API_TOKEN="把你的Token填在这里"
     ```
4. 本档零外部 Python 依赖，仅用 Python 3.10+ 标准库即可运行 `01`/`02` 免费 CPU 任务。

---

## 二、书生·端砚（Intern Discovery · 按月刷新算力点批处理）

1. 打开 [书生·端砚平台](https://discovery.intern-ai.org.cn/) 注册并完成实名认证（平台按月提供可刷新算力点）。
2. 进入 **个人中心 → 访问密钥（AK/SK）**（`https://discovery.intern-ai.org.cn/docs/userCenter/aksk`），创建并记下 `Access Key` 与 `Secret Key`。
3. 下载官方命令行客户端 `discovery-ctl`（v1.3.0）：
   - 在平台「数据集详情 → CLI 使用」页面下载对应系统的 `discovery-ctl` 可执行文件，放到系统 `PATH` 目录，或任意本地目录后设置 `DISCOVERY_CTL_PATH` 环境变量指向它。
   - 核对 Windows `v1.3.0` 官方文件 SHA-256（防下载损坏或篡改）：
     ```powershell
     Get-FileHash "$env:DISCOVERY_CTL_PATH" -Algorithm SHA256
     # 实测 v1.3.0 预期值：f591c22673ae60fe7300e1ecf292f443d45905cf52803fb8faf0bdef673cf0c6
     ```
   - 若官方后续升级新版本，核验确认无误后可通过 `DISCOVERY_CTL_SHA256=<新摘要>` 或 `DISCOVERY_CTL_SKIP_HASH=1` 适配。
4. 写入环境变量：
   - **Windows（PowerShell）**：
     ```powershell
     [Environment]::SetEnvironmentVariable("DISCOVERY_ACCESS_KEY", "你的AK", "User")
     [Environment]::SetEnvironmentVariable("DISCOVERY_SECRET_KEY", "你的SK", "User")
     [Environment]::SetEnvironmentVariable("DISCOVERY_CTL_PATH", "C:\tools\discovery-ctl.exe", "User")
     ```
   - **macOS / Linux**：
     ```bash
     export DISCOVERY_ACCESS_KEY="你的AK"
     export DISCOVERY_SECRET_KEY="你的SK"
     export DISCOVERY_CTL_PATH="/usr/local/bin/discovery-ctl"
     ```
5. 首次使用前运行一次认证登录：
   ```bash
   python skills/inkstone-compute/ink.py auth
   python skills/inkstone-compute/ink.py info
   ```

---

## 三、模力方舟（Moark · 沐曦 C550 按量 GPU / 代金券微调）

1. 打开 [模力方舟官网](https://moark.com/) 注册登录，在控制台领取或查看可用的算力代金券（如沐曦专区代金券）或充值余额。
2. 进入 **账号设置 → 访问令牌**（`https://moark.com/docs/openapi/v1`），创建包含算力管理权限的 API Key。
3. 安装本地客户端依赖（仅 `requests` 与 `paramiko` 两个包）：
   ```bash
   pip install -r skills/moark-compute/requirements.txt
   ```
4. 写入环境变量 `MOARK_API_KEY`：
   - **Windows（PowerShell）**：
     ```powershell
     [Environment]::SetEnvironmentVariable("MOARK_API_KEY", "你的Moark_API_Key", "User")
     ```
   - **macOS / Linux**：
     ```bash
     export MOARK_API_KEY="你的Moark_API_KEY"
     ```
5. 提醒：按量 GPU 开机按分钟计费且创建时预冻结 1 小时额度；`scripts/wish_run.py` 跑完后会自动关机销毁并复核 `instances 0`。

---

## 四、一键验证三平台就绪状态（只读、零费用）

新开一个终端窗口（让刚才写入的用户环境变量生效），在仓库根目录运行：

```bash
python scripts/wish_probe.py
```

输出中对应平台显示 `"available": true` 即说明配置成功，可以直接开始训练或微调。
