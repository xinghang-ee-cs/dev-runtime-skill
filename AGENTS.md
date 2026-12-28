# Skill 仓库与外部项目使用入口

本文件负责 Skill 的发现、安装、初始化、选择、路由、项目适配和统一安全原则。它不复制各 Skill 的完整规则，也不建立第二套 Runtime 治理。

## 1. 文件作用域

- 本顶层 `AGENTS.md` 对本仓库及其全部子目录生效。
- 更靠近目标文件的子目录 `AGENTS.md` 可以补充局部规则；发生冲突时遵循更近且更高优先级的有效指令。
- 本文件不要求每次读取全部 Skill 或全部 references。
- 选中 Skill 后，以该 Skill 的 `SKILL.md` 作为具体运行规则来源，并只按其路由加载必要 reference、Profile、模板和 Runtime 文件。

## 2. Skill 发现

Agent 必须扫描目标仓库实际存在的 Skill 目录，先读取每个候选 Skill 的 `SKILL.md` frontmatter 或等价元数据，再根据用户目标选择最匹配项。不得虚构不存在的 Skill，不得同时混用职责冲突的 Skill。

本仓库当前真实 Skill 清单如下：

| Skill | 主要用途 | 典型触发语句 | 是否允许修改文件 | 是否需要项目初始化 | 依赖档案或 reference | 不适用场景 |
| --- | --- | --- | --- | --- | --- | --- |
| `project-environment` | 维护公共项目索引与本机、服务器快照 | “刷新本地环境”“核对指定服务器” | 仅写公共环境目录 | 可独立初始化 | 项目证据、按需授权连接 | 部署或修改服务器 |
| `ui-ux-implementation` | 页面、组件与交互实现 | “实现这个表单” | 获准的前端与测试 | 否 | 受管任务按阶段读取合同 | 更改业务合同或发布 |
| `user-interaction-profile` | 整理开发经历和沟通偏好，提供交互建议 | “记住我的沟通偏好”“以后少讲术语” | 按用户要求维护本人私有偏好 | 否 | 可选的项目本地偏好 | 业务合同、身份鉴定、权限或操作授权 |
| `ai-code-inspection` | 路由代码检查与根因诊断；在四 Skill 流程中创建 Bugfix Case | “定位这个报错”“为已确认 Bug 建立修复合同”“检查 PR 合并准备” | Fast Lane 只诊断并形成 Case，由 Long 修改 | 是；首次使用初始化项目级环境档案 | 环境档案、`bugfix-fast-lane.md`、Step references | 上线、生产门禁、无准入猜测修复 |
| `planning-layer-runtime` | 正式规划与 Change Set；治理 Bugfix Case 的合同边界和最终生产基线更新 | “先做开发规划”“判定这个问题是否需要改规划” | 可写正式规划；Fast Lane 不改原 00–15 | 是；绑定正式规划目录和当前基线 | `references/00`–`14`、当前基线、正式规划目录 | 直接实现、测试执行、发布 |
| `long-task-orchestrator` | 执行正式 handoff；也消费 `bugfix-case/v1` 完成不限单元数的精确补丁 | “按计划实现”“修复这个 Bugfix Case” | 通过合同和门禁后可修改实现、测试及 Case 结果 | 是；需要 handoff 或已确认 Case | Runtime kernel、planning handoff 或 Bugfix Case | 未分流合同变化、人工/云端测试、上线 |
| `testing-layer-runtime` | 管理期次验收；也负责 Bugfix 定向测试、生产复验和上线后同类型问题验证 | “开始验收”“验证 Bugfix Case”“继续同类型问题测试” | 只写 Testing Runtime 或 Bugfix Case，不改业务代码/Planning SoT | 是；定位期次或 Case 并读取 Long 证据 | Long 交接/补丁结果、测试合同或 Bugfix Case | 开发实现、无理由重跑 Long 自动化、直接发布 |

发现流程：

```text
扫描真实 Skill 目录
→ 读取候选元数据
→ 按用户目标筛选
→ 只完整读取选中 Skill 的 SKILL.md
→ 按其路由加载必要资源
```

## 3. 版本检查、同步与期次锁定

- `skills-manifest.json` 是仓库当前版本事实的唯一来源；不得从 `package.json`、README、`SKILL.md` 或文件修改时间推断 Skill 版本。
- 后续版本默认在用户侧注册一次。共用 `~/.agents/skills/`、`~/.agents/.runtime-skills/runtime-skills.py` 和 `~/.agents/runtime-skills.lock.json`。锁记录来源、commit、各 Skill 版本、安装位置和内容摘要。项目默认不复制它们或提交安装锁。
- 每个 Agent 会话第一次使用已安装的 Runtime Skill 前，运行 `python "$HOME/.agents/.runtime-skills/runtime-skills.py" sync`。已有独立项目锁时沿用 `python .runtime-skills/runtime-skills.py sync --project .`。同一会话且锁文件未变化时不重复检查。
- 遵循锁文件 `policy.channel`。`stable` 只跟踪稳定版，缺失时默认使用该渠道。`prerelease` 只跟踪公开预发布版。`pinned` 只做本地校验，期次 `unpin` 不改变此设置。未经用户指定不切换渠道。
- `sync` 只在无本地漂移、无期次锁定且更新为兼容补丁版本时自动更新。次版本或主版本变化必须先展示版本差异并取得用户确认。
- 插件及多 Agent 渠道安装包只发布为预发布版，禁止直接进入稳定渠道或成为 GitHub Latest。预发布修订版仅可归档同系列旧预发布版，保留公开稳定版及其 Tag。
- 同一 `主版本.次版本` 系列发布新修订版本后，只向用户公开最新的 Release 和 Tag；旧修订版 Release 转为 Draft 保留维护记录，公开 Tag 删除。不同 `主版本.次版本` 系列继续公开保留，用于梯度灰度。
- 任何受管 Skill 或同步工具与锁文件摘要不一致时，停止自动覆盖，先运行 `diff` 并让用户决定保留本地修改还是采用发布版本。
- 新期次开始前先完成同步，再从项目根目录运行 `pin --project . --reason <期次或任务标识>`。共用安装的期次记录保存在项目 `.runtime/runtime-skills/`，用户锁只保留匿名锁定标识。任一期次活动时暂停共享更新，结束时仅对对应项目运行 `unpin --project .`。
- 只有期次已经关闭，或用户明确批准迁移并接受重新校验现有 Runtime/合同后，才运行 `unpin` 并更新。
- 网络或 GitHub 不可用时，至少运行 `verify`。本地副本全部匹配锁文件时可以继续使用已锁版本，但必须报告没有完成远端更新检查。

## 4. 用户侧注册和项目初始化

1. 默认运行 `python scripts/runtime-skills.py install --release latest`，安装最新稳定版到本机用户目录。明确指定渠道或维护者验证工作区内容时使用相应的 `--channel` 或 `--source`。后续版本更新同一份用户安装。
2. 安装时同时复制 `SKILL.md`、`agents/` 元数据、references、Profiles、模板和必要 Runtime bootstrap 资产；不要只复制单个 `SKILL.md`。
3. 各项目只保存自身环境、偏好、规划、运行状态和证据。只读不落盘。首次获准写入前运行 `python "$HOME/.agents/.runtime-skills/runtime-skills.py" init-project --project .`。用可重复的 `--artifact <项目相对路径>` 精确忽略额外的非源码产物，专用目录以 `/` 结尾。优先使用本地 Git 排除规则。不得整目录屏蔽源码、测试、项目文档或无关 Skill，保留已跟踪文件。用 `git check-ignore` 与 `git status` 核实。
4. 不复制其他项目已经填写的环境事实或运行状态。`ai-code-inspection` 安装包中的 `assets/runtime-templates/` 只作为初始化源；首次使用时在目标项目根目录创建 `.runtime/ai-code-inspection/`，检查状态从空闲模板开始，公共环境由 `project-environment` 维护。
5. 安装、更新和首次使用 Skill 都不自动创建 `AGENTS.md`、`CLAUDE.md` 或其子目录副本，也不复制本文件。已有指令文件且确需补充路由时，只选择当前平台实际读取的一个文件，保留项目原文，复用已有等价说明；仅由用户明确要求创建项目入口文件时才新建指令文件。
6. 仅在明确要求独立安装时传入 `install --project <项目目录>`，按平台传入 `--destination`。多平台写入同一个项目锁，默认忽略受管副本、同步入口和锁。
7. 旧项目卸载使用用户侧脚本 `uninstall-project --project <项目目录>` 预览，明确要求执行时加 `--apply`。仅移除锁记录内且摘要一致的受管安装，不移除任何项目资源、运行数据、规划、证据、其他 Skill 或用户侧安装。无锁不删，漂移先报告。
8. 平台没有固定 Skill 目录时，优先复用目标项目已有的指令文件声明 Skill 位置；没有现成指令文件时不要新增 `AGENTS.md`，由 Skill 目录和简短描述承担发现。

### 入口说明的最小化与幂等

- 路由说明最多一个块，使用 `<!-- runtime-skills:begin -->` 和 `<!-- runtime-skills:end -->` 标记，最多 10 个非空行、1200 字符；只说明同步入口、按任务选择已安装 Skill，以及读取其 `SKILL.md`。
- 写入前检查目标文件及已生效的项目指令；已有等价说明且没有变化时不写入，已有标记块时只在原位置更新，不反复追加，不按 Skill 或安装目录分别创建入口。
- 不复制 Skill 正文、references、完整生命周期、项目扫描结果或本仓库的维护与 GitHub 发布规则到入口文件。安装位置与版本以 `runtime-skills.lock.json` 为准，不另建清单事实源。
- 日常调用、恢复会话和 Runtime 初始化不重新生成入口文件。发现历史重复文件或大段内容时先报告路径与差异，不自动删除或覆盖项目指令。

## 5. 首次项目初始化

各 Skill 只读 `.runtime/project-environment/project.md`、`local.json` 和按需的 `servers/<target>.json`。首次初始化或事实变化由 `project-environment` 执行下列步骤。服务器仅在用户明确指定并授权时只读刷新。未安装时只核实任务必要事实，不另建环境副本。

```text
扫描仓库
→ 识别语言、框架、构建工具和包管理器
→ 识别前端、后端、服务、共享包、worker、CLI 和其他组件
→ 识别测试框架与测试层
→ 识别持久化方案、schema 和 migration 路径
→ 识别公共契约与生成工具
→ 识别 CI/CD 平台和全部相关 workflow
→ 识别真实 build/test/lint/typecheck/verify 命令
→ 更新公共环境索引，由调用方维护本阶段运行状态
→ 再运行 Skill
```

初始化只使用当前仓库证据和用户明确提供的约束。不得从 Skill 示例或其他项目推断技术栈；不得默认使用 Vue、React、NestJS、Prisma、TypeScript、某个 package manager、测试命令或数据库迁移命令。无法可靠确认的事实保持未确认并报告。

## 6. Skill 选择规则

```text
用户请求
→ 判断任务目标
→ 查找职责最直接的 Skill
→ 阅读该 Skill 的 SKILL.md
→ 加载必要环境档案和 reference
→ 确认检查范围、修改范围与权限
→ 执行任务
```

多个 Skill 都可能适用时：

- 选择职责最直接的 Skill 作为当前主治理 Skill。
- 不让检查 Skill 承担规划、发布或安全验收。
- 不让规划 Skill 直接修改生产代码。
- 不让实现 Skill 代替人工验收，也不让测试 Skill 重新承担开发期自动化。
- 不让发布流程代替日常代码检查。
- 必要时按 `planning → implementation → testing → 项目发布/安全流程` 顺序切换；每个阶段只保留一个主治理 Skill，完成明确 handoff 后再切换。

### Bugfix Fast Lane

已确认 `implementation_defect` 且当前 Planning 合同仍有效时，不创建新期次，也不修改原 00–15。使用追加式 `bugfix-case/v1`：

```text
Issue + ai-code-inspection 诊断/合同
→ fix/<BUG-ID>-short + Long 精确补丁
→ Testing 定向验证
→ PR/CI/仅经 PR 合并
→ 部署与原 Bug 生产复验
→ Testing 同类型问题扫描与定向验证
→ 关闭 Case 和 Issue
```

每次进入项目或收到部署返回时扫描未完成 `bugfix-case.json`。`deployed` 和 `original_bug_production_verified` 都不等于闭环；若状态为 `awaiting_similar_defect_verification`，必须突出提醒用户当前唯一下一步是继续 Testing，不能先宣告完成。新发现的同类型问题必须新建 Bug ID、Issue 和 Case，不得静默扩大原补丁。

## 7. 项目适配原则

通用 Skill 源文件不得存放目标项目的业务参数和长期环境事实。项目特定信息只写入：

- 目标项目的环境档案或 Runtime 目录；
- 目标项目已有配置和正式契约；
- 项目局部 `AGENTS.md`；
- 用户明确提供的需求和约束。

不得把项目名称、业务模块、企业名称、固定端口、固定域名、私有路径、用户名、密钥、真实数据库地址、真实部署环境或单个项目的 package script 回写到通用 Skill 源文件。

## 8. 规则优先级

在不与 Agent 平台或其他更高优先级指令冲突的前提下，仓库内按以下顺序解释：

```text
用户当前明确要求
→ 目标文件最近的 AGENTS.md
→ 当前选中的 SKILL.md
→ 当前 Skill 的 references 和 Profiles
→ 项目环境档案
→ 项目现有代码、配置、正式契约和测试事实
```

补充约束：

- 环境档案是稳定事实索引，不得覆盖更新、更直接的真实仓库事实；发现冲突时按选中 Skill 的规则纠正档案并报告。
- reference 不得覆盖 `SKILL.md` 的权限和 Runtime 治理。
- 技术栈 Profile 不得重新定义场景、范围、授权、问题分类或生命周期。
- 项目代码与正式契约冲突时，按选中 Skill 定义的事实优先级取证；没有明确依据时不得自行猜测。

## 9. 安全与修改原则

- 先识别检查范围与修改范围；读取权限不等于修改权限。
- 不修改范围外文件，不覆盖或清理用户未提交改动。
- 不自动执行发布、部署、数据库迁移或真实数据修改。
- 不自动读取、修改或输出真实密钥和环境变量。
- 未经用户明确要求，不执行 stage、commit、push、reset、checkout、stash 或创建/切换分支。
- 修改后运行目标项目已有的适用 build、test、lint、typecheck、schema 或契约验证命令。
- 无法验证时明确报告未执行项、原因和剩余风险。

## 10. GitHub 交付铁律

本仓库任何需要写入 GitHub 的变更都必须通过以下链路交付，不得跳步：

```text
创建或关联 Issue
→ 从最新默认分支创建专用分支
→ 仅向专用分支提交和推送
→ 创建关联 Issue 的 Pull Request
→ 等待全部适用 CI 检查完成并通过
→ 仅通过 Pull Request 合并
→ 合并后同步本地默认分支
```

强制约束：

- PR 正文必须关联对应 Issue；适合自动关闭时使用 `Closes #<issue-number>`。
- 禁止通过 Git CLI、GitHub API、Contents API、Git Data API、网页自动化或其他方式直接向 `main`、`master` 或仓库实际默认分支提交、推送、创建提交或移动 ref。
- README、文档、配置、测试、紧急修复、版本调整和 Release 准备同样适用，不得以改动较小、情况紧急或自动发布为理由绕过。
- 合并前必须核对 PR 范围、提交内容和全部适用 CI 结果。仓库未配置覆盖该改动的 CI 时，必须如实报告“无适用检查”，仍然只能通过 PR 合并，不得把未运行写成通过。
- Tag 和 GitHub Release 只能基于已经通过 PR 合并进入默认分支的提交，由仓库既有发布流程生成；不得用直接更新默认分支的方式触发发布。
- 工具、凭据、权限、分支保护或 CI 阻塞任一步时，立即停止并向用户报告；禁止退化为直接写默认分支，也禁止事后补建空 Issue 或无实际审查意义的 PR 伪造流程记录。

## 11. 外部用户快速开始

1. 使用同步工具安装到用户目录一次。新项目复用本机安装，首次写入前运行 `init-project`。
2. 如果项目已有入口指令文件，只合并一次精简的适用路由；不要把本 `AGENTS.md` 整体复制到目标项目，也不要为安装单独创建 `AGENTS.md`。
3. 运行 `verify`，确认所有 Agent 平台副本与锁文件一致。
4. 让 Agent 扫描项目并初始化公共环境索引和所需 Runtime 目录。
5. 先运行只读检查验证适配结果。
6. 确认识别出的技术栈、命令、范围和权限正确。
7. 再执行明确允许修改的任务。

通用示例指令：

```text
扫描当前项目，并初始化公共项目环境档案，不修改业务代码。

列出当前项目可用的 Skill，以及每个 Skill 适合处理的任务。

使用 ai-code-inspection 检查当前 Git 变更，只读并一次性反馈。

使用 ai-code-inspection 对当前项目做全量只读审计。

使用适合的 Skill 处理这个任务，并先说明选择理由和执行边界。
```
