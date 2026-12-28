---
title: 安装 Runtime Skills
description: 使用版本锁和同步工具，把 Runtime Skills 部署到一个或多个 Agent 平台。
sidebar:
  order: 1
---

## 准备条件

使用本仓库新版同步工具和 Python 3.10+。默认只需用户目录写权限。进入项目时按任务需要写入该项目的本地资料，安装不创建项目指令文件。

## 1. 注册到本机用户目录

```bash
python scripts/runtime-skills.py install --release latest
python "$HOME/.agents/.runtime-skills/runtime-skills.py" verify
```

`latest` 对应公开稳定版。首次安装也可用 `install --channel prerelease` 选择公开预发布版。按需重复传入 `--skill`，省略则安装该版本全部 Skill。后续使用同一个用户目录更新。

```text
~/.agents/
  runtime-skills.lock.json
  .runtime-skills/runtime-skills.py
  skills/<skill-name>/SKILL.md
your-project/
  .runtime/                 # 本项目的环境、偏好和跨期状态
```

在目标项目首次获准写入前执行以下命令。只读工作跳过。只初始化忽略规则，不复制 Skill。

```bash
python "$HOME/.agents/.runtime-skills/runtime-skills.py" init-project --project .
```

Git 默认忽略 `.runtime/`。在其他位置生成的规划、报告、测试证据和期次状态，按真实位置重复传入 `--artifact "相对路径"`。专用目录以 `/` 收尾。混合目录只列具体生成文件。优先写入本地 `.git/info/exclude`，无可用本地排除文件时写项目 `.gitignore`。用 `git check-ignore -v <路径>` 和 `git status --short` 核实，保留已有跟踪状态。

## 2. 复用已有项目路由

如果目标项目已有 `AGENTS.md`、`CLAUDE.md` 或其他入口文件，先复用已有等价路由；确实缺失时，只在当前平台实际读取的一个文件中维护 `<!-- runtime-skills:begin -->` 与 `<!-- runtime-skills:end -->` 短块，最多 10 个非空行、1200 字符。原位置更新，内容相同则不写入；不要复制本仓库完整 `AGENTS.md`，不要按 Skill 或安装目录重复创建入口。没有入口文件时直接使用 Skill 的目录和描述，安装、更新、首次使用和 Runtime 初始化都不自动创建 `AGENTS.md` 或 `CLAUDE.md`。路由只需表达以下内容：

| 任务意图 | 应读取的入口 |
|---|---|
| 开发前的需求和方案规划 | 已安装的 `planning-layer-runtime/SKILL.md` |
| 执行已确认的完整开发任务 | 已安装的 `long-task-orchestrator/SKILL.md` |
| 人工、设备、云端和最终验收 | 已安装的 `testing-layer-runtime/SKILL.md` |
| 检查当前代码改动 | 已安装的 `ai-code-inspection/SKILL.md` |

项目自己的命令、账号边界、环境事实和发布流程应继续写在项目文档中，不要回填进通用 Skill。

## 3. 让首次运行发现项目事实

第一次运行 `ai-code-inspection` 时，Agent 从已安装的 `ai-code-inspection/assets/runtime-templates/` 初始化项目根目录 `.runtime/ai-code-inspection/`，再检查目标仓库的真实组件、语言、框架、包管理器、脚本、持久化、契约和 CI 配置，填写稳定环境事实。

只有无法从仓库可靠判断的信息才需要询问。不要从另一个项目复制环境结论。

## 4. 同步与卸载旧项目副本

新会话首次使用前运行 `python "$HOME/.agents/.runtime-skills/runtime-skills.py" sync`。在目标项目开始期次时用同一脚本执行 `pin --project . --reason <期次标识>`，结束后执行 `unpin --project .`。详见[版本与更新机制](../../reference/versioning-and-updates/)。

旧项目迁移时，先校验用户安装，再在项目根目录执行预览。仅在确认删除清单后加 `--apply`。

```bash
python "$HOME/.agents/.runtime-skills/runtime-skills.py" uninstall-project --project .
python "$HOME/.agents/.runtime-skills/runtime-skills.py" uninstall-project --project . --apply
```

卸载只处理项目锁中的已校验副本、项目同步脚本和安装锁。保留用户安装、其他 Skill、指令、源码、运行数据和规划证据。无锁时跳过，有活动期次、本地漂移或路径异常时停止。已跟踪的安装文件如被移除，Git 会显示删除记录，脚本不暂存、不提交。

## 下一步

继续阅读[选择正确的 Skill](../choosing-a-skill/)，了解各个入口之间的区别。
