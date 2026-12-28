---
title: 版本与更新机制
description: Runtime Skills 的版本事实、安装锁、使用前同步、期次锁定和发布规则。
sidebar:
  order: 2
---

## 单一事实源

| 文件或对象 | 职责 | 禁止承担的职责 |
|---|---|---|
| `skills-manifest.json` | 当前仓库 Release 版本、同步工具版本、每个 Skill 的独立版本和路径 | 不记录某个目标项目装了什么 |
| GitHub tag / Release | 固定一组仓库快照和人类可读更新记录；由 Release 的预发布标记区分验证版与稳定版 | 不表示目标项目已经升级 |
| 用户目录 `~/.agents/runtime-skills.lock.json` 或独立项目的 `runtime-skills.lock.json` | 记录实际安装来源、commit、Skill 版本、位置和内容摘要 | 不定义最新版本 |
| README 和教程 | 解释安装、更新与版本规则 | 不保存当前版本数字 |
| `SKILL.md` | Skill 的触发条件、工作流和边界 | 不增加 `version` frontmatter |

`package.json` 只属于 Astro/Starlight 文档站，它的版本不得用于判断 Skill 新旧。

## 安装

在本仓库用新版工具安装一次。后续各项目共用用户目录中的版本。

```bash
python scripts/runtime-skills.py install --release latest
python "$HOME/.agents/.runtime-skills/runtime-skills.py" verify
```

默认安装到 `~/.agents/skills/`，同步脚本和锁保存在 `~/.agents/` 下。当所选旧版附带的工具尚不支持用户安装时，保留本次安装器作为用户同步工具，锁中分别记录实际使用的工具和 Skill 版本。只在明确要求独立副本时传入 `--project /path/to/project`，可重复 `--destination` 绑定多个平台。旧项目继续使用自己的锁和同步脚本。

项目首次获准写入前执行 `python "$HOME/.agents/.runtime-skills/runtime-skills.py" init-project --project .`。默认忽略 `.runtime/`，新增报告、规划、证据等用 `--artifact <相对路径>` 精确忽略。旧项目可用 `uninstall-project --project .` 预览删除受管副本，加 `--apply` 才执行。详见[项目初始化和卸载](../../tutorials/getting-started/)。

`--release latest` 是普通用户的稳定入口，只解析 GitHub 标记为稳定的最新 Release，不会选中预发布或 Draft 版本。当前稳定版本以 GitHub 最新公开稳定 Release 为准，可通过 `latest` 获取。维护者需要验证尚未发布的本地内容时，才使用 `--source /path/to/dev-runtime-skill`，此时锁文件会记录实际分支和 commit，而不会伪装成 Release。

### 系统风险测试稳定版

系统风险覆盖、线上运行/部署验证与 CI 回归对账的增强版已晋升为稳定版，可通过 `latest` 获取。测试职责仍由 Testing 主导，Long 只增加承接测试代码/CI 配置和实现修复的说明，Planning 合同不扩写专项清单。

升级该稳定版后，旧 Testing Runtime 仍能恢复；但最终通过或 current Release Handoff 前，必须按 Testing `references/07-system-risk-testing.md` 在现有矩阵补齐 `system_risk_coverage`、对应正式结果/证据和快照摘要。旧有效证据可复用，不重写 Planning 00–15，不倒拨阶段或把未验证项改为通过。活动期次的 pin 和显式升级确认规则保持不变。

### 迁移已有的无版本副本

目标目录已经存在但没有 `runtime-skills.lock.json` 时，首次 `install` 不会直接覆盖。工具会列出发布版相对旧副本将新增、修改和删除的文件。用户确认愿意采用发布版后，再运行同一安装命令并增加：

```bash
--overwrite-local-changes
```

工具随后统一替换所有目标副本、安装项目内同步入口并生成锁文件，不创建或改写 `AGENTS.md`、`CLAUDE.md`。Agent 复用已有等价路由；确实缺失时只在当前平台实际读取的一个已有指令文件中维护最多 10 个非空行、1200 字符的 `<!-- runtime-skills:begin -->` / `<!-- runtime-skills:end -->` 短块，原位置更新且相同内容不写入。不复制本仓库的完整入口规则，不重复创建、追加或覆盖项目原文；没有指令文件时，不为安装或更新自动创建。

## 更新渠道

同步工具 0.2.0 起，所有安装目录共用 `runtime-skills.lock.json` 的 `policy.channel`。Agent 在会话首次调用时执行 `sync`，没有后台定时任务。由平台管理的插件由平台负责升级。

| 渠道 | 同步行为 |
|---|---|
| `stable` | 跟踪 GitHub Latest，跳过预发布版和草稿。旧锁文件缺少渠道时沿用此设置。 |
| `prerelease` | 只跟踪公开预发布版。若同时有同系列补丁和更高系列，先安装兼容补丁，再提示确认跨系列升级。 |
| `pinned` | 只校验本地副本。恢复跟踪后才能升级。期次结束时的 `unpin` 不改变渠道。 |

首次安装可用 `install --channel prerelease` 选择公开预发布版。指定标签时默认跟踪该标签的渠道。所有期次结束且本地校验通过后，可用以下任一命令修改用户渠道。切换只改变策略，不立即换版。

```bash
python "$HOME/.agents/.runtime-skills/runtime-skills.py" channel --set prerelease
python "$HOME/.agents/.runtime-skills/runtime-skills.py" channel --set stable
python "$HOME/.agents/.runtime-skills/runtime-skills.py" channel --set pinned
```

### 保留独立项目安装时从 v2.0.0 迁移

v2.0.1 公开后，使用 v2.0.0 的项目需要先确认同步工具从 0.1.2 升级到 0.2.0，再执行一次以下命令以跟踪预发布版。如果该标签已归档，请先核对同系列最新公开标签和版本差异。

```bash
python .runtime-skills/runtime-skills.py update --project . --release v2.0.1 --allow minor
python .runtime-skills/runtime-skills.py channel --project . --set prerelease
python .runtime-skills/runtime-skills.py verify --project .
```

## 使用前同步

在使用用户安装的项目中执行以下命令。

```bash
python "$HOME/.agents/.runtime-skills/runtime-skills.py" sync
```

每个 Agent 会话第一次使用任一 Runtime Skill 前执行一次。同一会话中，锁文件没有变化时不重复执行。

`sync` 的判断顺序：

1. 校验所有安装目录和同步工具是否匹配锁文件摘要。
2. 如果存在本地修改或平台间漂移，停止覆盖。
3. 如果存在活动期次锁定，只验证当前版本，不远端更新。
4. 固定渠道只做本地校验，其他渠道查询对应的公开 Release。
5. 默认仅在整套发布、受管 Skill 和工具的变化均不超过补丁级别时自动更新。
6. 次版本或主版本只报告变化，等待明确确认。
7. 更新成功后一次性替换全部受管副本和锁文件。

远端不可用时，已安装副本全部通过本地校验即可继续使用锁定版本，但 Agent 必须说明没有完成最新版本检查。

## 活动期次锁定

从目标项目根目录执行以下命令。期次原因和版本留在项目 `.runtime/runtime-skills/phase-pin.json`，用户锁只保存匿名标识。任何一个项目的期次仍活动时，共享安装暂停自动更新。

```bash
python "$HOME/.agents/.runtime-skills/runtime-skills.py" sync
python "$HOME/.agents/.runtime-skills/runtime-skills.py" pin --project . --reason phase-01
```

期次关闭后，在同一项目中解除锁定。删除或归档项目之前应先解除本项目的锁定。

```bash
python "$HOME/.agents/.runtime-skills/runtime-skills.py" unpin --project .
```

如必须中途迁移，先让用户确认，再解除锁定、查看差异、升级，并重新验证受影响的 Planning Baseline、Handoff 和 Runtime 状态。

## 手动检查和升级

```bash
# 只校验本地副本
python "$HOME/.agents/.runtime-skills/runtime-skills.py" verify

# 校验并检查最新 Release
python "$HOME/.agents/.runtime-skills/runtime-skills.py" status --check-remote

# 列出即将新增、修改和删除的文件
python "$HOME/.agents/.runtime-skills/runtime-skills.py" diff

# 明确接受次版本更新
python "$HOME/.agents/.runtime-skills/runtime-skills.py" update --allow minor

# 明确接受主版本更新
python "$HOME/.agents/.runtime-skills/runtime-skills.py" update --allow major
```

检测到本地修改时，先执行 `diff`。只有用户明确决定放弃本地修改后，才可使用 `--overwrite-local-changes`；不得由 Agent 自行推断。

常用返回码：

| 返回码 | 含义 |
|---|---|
| `0` | 本地版本可用；也可能是远端暂时不可用但本地校验通过 |
| `1` | 命令参数、版本门禁、期次锁定或来源校验失败 |
| `2` | 检测到文件缺失、本地修改或多平台副本漂移 |
| `10` | 有次版本或主版本待确认，同系列补丁可能已安装 |

## 版本升级口径

| 级别 | 适用变化 |
|---|---|
| PATCH | 表达修正、缺陷修复，以及不改变持久化结构、输出合同、门禁或交接兼容性的调整 |
| MINOR | 向后兼容的新能力、新可选字段或新工作流分支 |
| MAJOR | Runtime 文件结构、状态枚举、门禁、安装布局或跨 Skill 交接合同的破坏性变化 |

每次修改 `skills/<name>/`，必须同时提升清单中该 Skill 的版本和仓库 `release_version`。修改同步工具时必须提升工具版本和 `release_version`。CI 会阻止内容已变化但对应版本未提升的 PR。

修订版本是同一 `主版本.次版本` 系列中的直接替代版本：用户侧 `sync` 检测到兼容的 PATCH 变化后自动更新。GitHub 只向用户公开每个系列最新的 PATCH Release 和 Tag；新的修订版本成功发布后，工作流把同系列旧 Release 转为 Draft 以保留记录，并删除其公开 Tag。主版本或次版本变化时保留旧系列，使不同系列可以并存并用于梯度灰度。

## 发布

1. 修改受影响的 Skill 或同步工具版本，并同步提升 `release_version`。
2. 通过清单校验和同步工具测试。
3. 合并发布变更到 `main`。
4. Release workflow 重新校验 `main`，自动创建与 `skills-manifest.json` 中 `release_version` 一致的 tag。
5. workflow 根据清单中的 `repository.channel` 创建稳定版或预发布版 GitHub Release，并生成 Release Notes；Release 已存在时，工作流仍会校正其预发布标记。
6. 新 Release 成功发布后，workflow 把同一渠道和 `主版本.次版本` 系列中更旧的 Release 转为 Draft，并删除其公开 Tag；不同系列不受影响。

不需要维护者在终端手工推送 tag。缺失 Release 时，可以在 GitHub Actions 中手动运行 `Release Runtime Skills` workflow；它仍以最新 `main` 和清单版本为准。

稳定 Release 是普通用户的使用入口。预发布 Release 供指定标签或选择预发布渠道的验证者使用，不会被 `latest` 自动选中。Draft 仅保留维护记录，不提供给普通用户，同系列旧 PATCH 的公开 Tag 被删除后也不能再用于安装或回退；需要灰度保留时应提升 MINOR 或 MAJOR。`main` 可以包含尚未发布的下一版内容，但目标项目的自动同步只消费公开的 GitHub Release，不直接追随移动的 `main`。
