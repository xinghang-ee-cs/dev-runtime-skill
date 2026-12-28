---
name: planning-layer-runtime
description: 用 draw.io 展示业务流程，归类确认边界，生成规划合同并按授权接续 Long。也处理变更和 Bugfix 合同边界。
---

# 开发规划

涉及页面时使用 `ui-ux-implementation` 的设计分支，不在 Planning 中实现。下文和 references 里的 `<ui-ux-implementation>` 指实际安装根目录，设计规则 11、示例 12 由该 Skill 提供。缺失时只暂停相关 UI 合同，继续独立工作。


公共环境只读 `.runtime/project-environment/project.md`、`.runtime/project-environment/local.json`，涉及指定服务器时参考 `.runtime/project-environment/servers/<target>.json`。缺失或过期时由 `project-environment` 更新；未安装或只读时仅核实当前任务所需事实，不另建环境档案。禁止自动连线，缓存不证明就绪。


先按 `references/09-execution-intent-guard.md` 判断执行边界。Planning 只负责规划。进入开发时必须切换到 Long。

- **聊想法**。用户明确只想口头讨论、比较方案或不要文件时，按下方「简案」直接回答，到此结束。
- **做正式计划**。提出业务想法、梳理流程或要求开发规划时，默认按 00 §4 先交付 draw.io 流程图，再集中确认边界。按 10 §0 选择审阅方式并接续 Long。无需先走简案，也不让用户选模式。
- **继续已有工作**。恢复、修订、处理反馈或 Bug 时先定位原工作，按 07、08 或 14 路由。已有待确认事项优先，不能把“简单说说”当作放弃现有进度。

## 简案

用几句话给出建议，说明目标、最小范围和一个可观察的成功标准。比较方案时讲清关键取舍。按需核实事实，标明影响判断的假设。信息足够就停，有关键分歧最多问一个问题。

例如用户说“想让大家更容易找到上次看的内容，先聊聊”，可以回答：

> 建议先在首页放一个“继续阅读”入口，只保留最近一篇。重新打开应用后，点一次就能回到上次读到的位置。先假设只在同一台设备上使用，换设备也要能接着读吗？

简案不启动期次、不写文件、不产生正式确认或交接。用户随后要求正式规划时，复用已有信息，核实假设后再确认。正式的 `planning_only` 仍走完整规划流程。

## 正式规划

1. 按下方路径绑定和 07 §2 核实现状。按 00 §4 交付 draw.io 图与同版预览，集中给出异常处理建议。按 10 §0 一次确认流程、边界、交付去向与开发授权，已明确的事项不重复问。
2. 按 07 §9 汇总已确认事实，按 03、06 §15 和 10 §1–4 一次装配全部适用文档。内部按 07 §11 核对。执行交接时确认 13 后冻结基线并派生 14/15 空白框架。仅规划时不生成 13–15。
3. 交接包准备完毕，进入 Long 准入前按 10 §0、§7–8 分流。已知有开发经验才主动提供一次可选的整合 PRD，其他用户默认跳过。按已确认的授权切换 long-task-orchestrator，执行到本地可测或真实阻断。Planning 自身不实现、不代替测试或发布。

需要调整表达或判断是否提供 PRD 时，可向已安装的 `user-interaction-profile` 只读获取相关建议。当前明确表达优先。缺失或不可用时用业务语言，不询问职业或写个人档案，不阻塞任务。

## 按需读取

只打开当前步骤和受影响的章节。下列编号均在 `references/` 下。

- `references/00-planning-user-discovery.md`：业务流程图、异常推演、事实核验和范围确认。
- `references/01-planning-core-rules.md`：规划层核心约束、跨期需求池边界、完整一期事实链、Planning Execution Baseline 与 Change Set 唯一承载边界、项目当前基线与前端体验事实、期次关闭、Planning 追踪 ID 与实现命名隔离。
- `references/02-planning-change-levels.md`：变更影响分级、期内范围扩展准入、多 Change Set 生命周期、冻结基线后的增量执行选择与 carried-forward pending 任务保护。
- `references/03-planning-doc-responsibility.md`：文档清单、职责、上游 SoT、下游输出和禁止内容。
- `references/04-planning-format-spec.md`：AI Runtime 文件位置、需求池格式、ARCH 实现承接策略、TASK 命名与实现参数状态、`current-interaction.yaml`、ID、引用和验收结构。
- `references/05-planning-priority-system.md`：规划优先级、严重性、发布阻塞与下游验证门禁语义。
- `references/06-planning-capability-governance.md`：外部能力、SDK、OpenAPI、MCP、AI 提供方、官方 SoT、证据门禁与 Runtime 门禁治理。
- `references/07-planning-conversation-runtime.md`：项目现状、交接合同、定稿检查和期次关闭。
- `references/08-planning-recovery-runtime.md`：上下文压缩与中断恢复、Change Triage 后的精确 Planning Recovery、失效传播、恢复门禁与增量恢复。
- `references/09-execution-intent-guard.md`：Execution Boundary Kernel。所有输入的 execution intent 判定、阻断结果和语义转向规则的唯一事实来源。
- `references/10-planning-document-interaction-runtime.md`：业务确认、装配、开发前依赖和一次性 PRD。
- `<ui-ux-implementation>/references/11-planning-ui-ux-execution-contract.md`：涉及正式页面或用户可见交互时必读；定义 copy-ready Prompt、页面/模块实现合同、UX 状态迁移、版本化资产、精确 Handoff 绑定及 UI/UX Execution Readiness Gate。
- `<ui-ux-implementation>/references/12-planning-ui-ux-execution-example.md`：生成或审查 execution-ready 05 时按需读取的完整结构示例；示例值不得当作目标项目事实。
- `references/13-planning-database-persistence-contract.md`：涉及业务数据持久化、数据库、现有/远程数据库、数据迁移或数据库环境时必读；定义第一阶段业务化数据发现、09 数据库决策合同和确定性校验。
- `references/14-bugfix-case-governance.md`：已确认实现缺陷的追加式 Case 目录、原 00–15 只读例外、Planning 退出条件和最终生产基线更新门禁。

## Project Path Binding

首次进入目标项目时，先根据仓库现有约定和正式文档位置绑定本项目路径，不得把本 Skill 中的占位符当作固定目录：

```yaml
planning_root: <项目正式规划根目录>
requirement_pool_path: <planning_root>/REQUIREMENT-POOL.md
phase_planning_directory: <当前规划期次或工作包目录>
phase_planning_runtime_directory: <phase_planning_directory>/planning-runtime
project_current_baseline_path: <项目当前事实基线文件>
```

规则：

- 优先复用目标项目已有规划目录、期次组织方式和当前事实文件。
- 只读不落盘。首次写入前在目标项目运行 `python "$HOME/.agents/.runtime-skills/runtime-skills.py" init-project --project .`，重复 `--artifact <相对路径>` 排除新增规划文档、图、基线、需求池和期次状态。仅当目录专用于生成产物时可按目录排除（路径以 `/` 结尾）。工具不可用时在 Git 本地排除文件中精确登记。用 `git check-ignore` 核实，保留项目源码、其他文档与既有跟踪状态。
- 若项目尚无对应位置，只在本次职责确实需要时创建最小项目级路径，并将真实路径写入 `.runtime/planning-layer-runtime/project-profile.yaml` 或当前 Planning Context。
- 优先复用项目正式规划根目录下已有的需求池等价文件；不存在时，`<requirement_pool_path>` 绑定为 `<planning_root>/REQUIREMENT-POOL.md`，仅在第一次真实写入延期需求时创建，不预建空文件。
- 路径选择必须来自目标项目事实，不得默认使用本 Skill 来源项目的目录、期次名称或文档位置。
- `<planning_root>`、`<requirement_pool_path>`、`<phase_planning_directory>`、`<phase_planning_runtime_directory>` 与 `<project_current_baseline_path>` 仅是静态规则中的语义占位符；写入项目前必须解析为真实路径。
- 目标位置唯一且可从仓库事实确认时直接绑定；存在多个候选、缺少写入权限或会改变已有 SoT 归属时，停止并请求用户确认。

## 进度、变更与隐私

- 按 04 §1.1 绑定项目和当前基线。本期在业务评审、批次完成、阻断或交接时按 04 §1.2 合并保存检查点。关键授权及 Change Set 用 07 §12 记录。普通问答不记日志。
- 正式业务事实保存在 00–15。延期需求只写唯一需求池，按 04 §1.3 增删。明确区分生产现状、未发布成果和目标。
- 中断按 08 恢复。冻结后只按 02 的 Change Set 修订受影响部分，保留已完成事实和仍待执行的任务。执行或验收反馈先按 07 §9.2 分类。有效合同下的实现缺陷按 14 处理，不重开期次。恢复时如有未完成 Case，优先按 next_required_action 路由。实际发布确认后按 07 §9.3 更新基线并关闭期次，此后 00–15 只读。
- 静态 Skill 不携带项目状态。首次写入前检查忽略和共享策略。项目级 .runtime 和期次 planning-runtime 默认私有。不得收集凭据、完整对话、原始运行日志、敏感环境值或可识别个人的机器信息。开发前依赖只核对存在性、责任人和脱敏证据。
