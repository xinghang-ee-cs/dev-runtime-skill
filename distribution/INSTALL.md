# Runtime Skills 插件预发布渠道

插件和桌面安装包仅供显式选择预发布版的用户验证。GitHub Latest 和普通项目安装继续使用稳定版。

解压后运行 `python install.py` 或使用图形界面的「本机用户安装」。工具包按对应发布版本写入用户目录 `~/.agents/skills/`，所有支持该路径的项目共用。只需安装一次。首次安装跟踪工具包渠道，可用 `--channel stable`、`--channel prerelease` 或 `--channel pinned` 指定更新策略。已有安装沿用原设置，切换渠道用 `python "$HOME/.agents/.runtime-skills/runtime-skills.py" channel --set prerelease`。

在项目中首次获准写入前运行 `python "$HOME/.agents/.runtime-skills/runtime-skills.py" init-project --project .`。环境与运行记录按项目保存。Git 默认忽略 `.runtime/`，额外非源码产物重复传入 `--artifact <项目相对路径>`。专用目录以 `/` 结尾。避免忽略源码和混合目录。会话首次使用前运行 `python "$HOME/.agents/.runtime-skills/runtime-skills.py" sync`，默认仅自动安装兼容补丁。客户端管理的插件由客户端更新。

下载 [Windows / CLI 安装工具包](https://github.com/xinghang-ee-cs/dev-runtime-skill/releases/download/v2.0.1/runtime-skills-install.zip)、[ChatGPT 插件](https://github.com/xinghang-ee-cs/dev-runtime-skill/releases/download/v2.0.1/runtime-skills-openai.zip) 或 [WorkBuddy 市场导入包](https://github.com/xinghang-ee-cs/dev-runtime-skill/releases/download/v2.0.1/runtime-skills-workbuddy.zip)。需要项目目录和 Python 3.10+ 才能执行项目检查、验证器和持久化 Runtime。Windows 用户解压工具包后双击 `Install.cmd`，选择客户端和目标目录。其他桌面系统可运行 `python install-gui.py`；没有图形环境时使用下表命令。安装后在新会话输入「使用 ai-code-inspection，只读检查当前项目的 Git 变更」，也可按名称调用规划、实现或测试。

| 产品 | 安装与首次使用 |
| --- | --- |
| ChatGPT | 有 Upload plugins 权限的成员上传 `runtime-skills-openai.zip`，按工作区权限分享后，其他成员从插件列表安装 Runtime Skills。要让普通用户从公共目录点击安装，维护者须在 OpenAI 开发者平台提交此 ZIP，待审核发布后分享实际插件页。 |
| Codex | 默认运行 `python install.py`。选择市场插件时，改用固定位置的工具包运行 `python install.py codex`，两种方式选一种。 |
| DeepSeek Harness（dsh） | `python install.py dsh` 使用用户级共用目录。 |
| WorkBuddy | `python install.py workbuddy` 使用用户级共用目录。也可使用独立的 `runtime-skills-workbuddy.zip` 向开放平台提交组合技能。 |
| 豆包工作独立客户端 | 在目标豆包工作环境中解压工具包，执行 `python install.py doubao --skills-root "<该环境已有的 workspace/.user_skills 绝对路径>"`。如果当前目录在对应 workspace 内，可直接执行 `python /安装目录/install.py doubao`。可请豆包工作根据当前已加载 Skill 的位置确定该目录并执行。 |

仅在明确需要独立项目副本时，为 dsh 或 WorkBuddy 追加 `--project "<项目绝对路径>"`。项目安装按锁校验，受管副本、工具和锁默认忽略。豆包沿用当前客户端的工作区。安装器会校验所有目录安装。

## 卸载旧项目安装

用工具包中的脚本执行预览。确认后加 `--apply`。旧项目自身的同步脚本可能尚不支持该命令。

```bash
python scripts/runtime-skills.py uninstall-project --project "<旧项目绝对路径>"
python scripts/runtime-skills.py uninstall-project --project "<旧项目绝对路径>" --apply
```

只移除项目安装锁、同步脚本和已验证的受管 Skill。保留用户安装、其他 Skill、指令文件、源码、规划、运行记录和测试证据。没有锁时跳过。遇到本地改动、锁定期次或异常路径时停止。

维护者在仓库根目录运行 `python scripts/build-channel-packages.py`，输出在 `build/channel-packages/`。使用 `--output` 可指定输出目录。安装工具的 `--source <checkout>` 可离线验证 dsh、WorkBuddy 和豆包；预发布安装器固定使用工具包对应版本，常规项目安装命令的 --release latest 仍使用稳定源。

平台依据：[OpenAI 插件包](https://developers.openai.com/plugins/build/plugins)、[ChatGPT 工作区插件权限](https://learn.chatgpt.com/docs/enterprise/apps-and-connectors#choose-what-members-can-do-with-plugins)、[OpenAI 插件提交](https://developers.openai.com/plugins/deploy/submission)、[dsh 技能目录](https://deepseek-harness.github.io/deepseek-harness/en/reference/subsystems/skills)、[WorkBuddy 技能市场](https://open.workbuddy.cn/docs/skill)、[豆包工作](https://www.doubao.com/work)。WorkBuddy 的项目路径和豆包独立端的已有工作区路径分别依据桌面客户端随附的 skill-creator 和 skill-creator-for-work 使用说明。
