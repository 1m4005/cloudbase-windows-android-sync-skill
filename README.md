# 从单机软件到双端云同步：基于腾讯云 CloudBase 的 Windows 与 Android 互通开发实战 Skill

源自一个历经 67 轮开发与验证的实际项目。这里用虚构待办事项复现核心问题。手机离线完成任务，电脑同时修改，网络恢复后即使响应丢失，也要让两端得到同一份结果。

[云端接入与验收](CLOUDBASE.md) · [实施步骤](SKILL.md) · [离线演示](scripts/demo.py)

一个面向 Codex 的中文 Skill。适合把已有单机应用扩展到桌面和手机，尤其适合 Python / SQLite、Kotlin / Room、Node.js 和 CloudBase PostgreSQL 的组合。

核心目标是让同一笔修改经得起断网、重启、重传、并发修改和跨端回读。这里提供实施顺序、验收条件与离线参考程序。应用源码、云端迁移脚本和托管服务需要在你的项目中实现。

## 先验证，再接入

1. 使用 Python 3.10+ 在仓库根目录运行 `python scripts/demo.py`。仅使用标准库和临时 SQLite 文件，无需云账号。预期输出 `PASS events=4 pending=0 current=open`。
2. 把本仓库下载并解压，将包含 SKILL.md 的目录命名为 `cloudbase-windows-android-sync-skill`，放入 `$CODEX_HOME/skills/`，默认位置为 `~/.codex/skills/`。保留 CLOUDBASE.md 和 scripts 子目录。已有同名技能时先检查差异，避免覆盖。
3. 在目标项目打开新会话，输入以下请求。

> 使用 $cloudbase-windows-android-sync-skill，找出实际数据入口，用一个合成待办事项跑通双端同步。先做本地验证，列出接入真实环境前缺少的证据。不要部署或修改线上数据。

[完整实施步骤](SKILL.md) · [可运行的离线示例](scripts/demo.py)

示例用两个独立客户端库和一个本机事件库模拟消息传输。演示中的短 ID 和单对象模型仅用于讲解。运行通过只能证明样例中的事件行为，真实认证、网络、数据库权限及移动系统后台调度仍需分别验收。
