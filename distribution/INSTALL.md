# Runtime Skills 插件预发布渠道

插件和桌面安装包仅供显式选择预发布版的用户验证。GitHub Latest 和普通项目安装继续使用稳定版。

v2.0.0 是七个 Skill 拆分及流程调整后的预发布版本，沿用 v1.4.0 的技能内容，已安装该版的项目无需重复安装。

下载 [Windows / CLI 安装工具包](https://github.com/xinghang-ee-cs/dev-runtime-skill/releases/download/v2.0.0/runtime-skills-install.zip)、[ChatGPT 插件](https://github.com/xinghang-ee-cs/dev-runtime-skill/releases/download/v2.0.0/runtime-skills-openai.zip) 或 [WorkBuddy 市场导入包](https://github.com/xinghang-ee-cs/dev-runtime-skill/releases/download/v2.0.0/runtime-skills-workbuddy.zip)。需要项目目录和 Python 3.10+ 才能执行项目检查、验证器和持久化 Runtime。Windows 用户解压工具包后双击 `Install.cmd`，选择客户端和目标目录。其他桌面系统可运行 `python install-gui.py`；没有图形环境时使用下表命令。安装后在新会话输入「使用 ai-code-inspection，只读检查当前项目的 Git 变更」，也可按名称调用规划、实现或测试。

| 产品 | 安装与首次使用 |
| --- | --- |
| ChatGPT | 有 Upload plugins 权限的成员上传 `runtime-skills-openai.zip`，按工作区权限分享后，其他成员从插件列表安装 Runtime Skills。要让普通用户从公共目录点击安装，维护者须在 OpenAI 开发者平台提交此 ZIP，待审核发布后分享实际插件页。 |
| Codex | 解压 `runtime-skills-install.zip` 到固定位置，运行 `python install.py codex`。使用 Codex CLI 的 marketplace 和 plugin add 注册并安装包含七个 Skill 的插件。 |
| DeepSeek Harness（dsh） | 解压安装工具包，运行 `python install.py dsh --project "<项目绝对路径>"`。七个 Skill 安装到该项目的 `.agents/skills`。 |
| WorkBuddy | 同一工具包执行 `python install.py workbuddy --project "<项目绝对路径>"`，然后在 WorkBuddy 打开这个项目。也可使用独立的 `runtime-skills-workbuddy.zip` 向 WorkBuddy 开放平台提交组合技能，审核发布后用户在技能市场点「+」。同一项目选一种入口。 |
| 豆包工作独立客户端 | 在目标豆包工作环境中解压工具包，执行 `python install.py doubao --skills-root "<该环境已有的 workspace/.user_skills 绝对路径>"`。如果当前目录在对应 workspace 内，可直接执行 `python /安装目录/install.py doubao`。可请豆包工作根据当前已加载 Skill 的位置确定该目录并执行。 |

dsh、WorkBuddy 和豆包的目录安装从安装工具包对应的 GitHub Release 获取同版七个 Skill，使用仓库的安装器写入受管副本、版本锁和同步工具，随后执行 verify。已有项目按原有锁定和漂移规则更新。豆包在自己的 workspace 写入锁和工具。Codex 和 ChatGPT 由插件管理器管理插件版本。

维护者在仓库根目录运行 `python scripts/build-channel-packages.py`，输出在 `build/channel-packages/`。使用 `--output` 可指定输出目录。安装工具的 `--source <checkout>` 可离线验证 dsh、WorkBuddy 和豆包；预发布安装器固定使用工具包对应版本，常规项目安装命令的 --release latest 仍使用稳定源。

平台依据：[OpenAI 插件包](https://developers.openai.com/plugins/build/plugins)、[ChatGPT 工作区插件权限](https://learn.chatgpt.com/docs/enterprise/apps-and-connectors#choose-what-members-can-do-with-plugins)、[OpenAI 插件提交](https://developers.openai.com/plugins/deploy/submission)、[dsh 技能目录](https://deepseek-harness.github.io/deepseek-harness/en/reference/subsystems/skills)、[WorkBuddy 技能市场](https://open.workbuddy.cn/docs/skill)、[豆包工作](https://www.doubao.com/work)。WorkBuddy 的项目路径和豆包独立端的已有工作区路径分别依据桌面客户端随附的 skill-creator 和 skill-creator-for-work 使用说明。
