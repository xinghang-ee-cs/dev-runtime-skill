# Planning Document Interaction Runtime

## 目录

- 0. 业务确认、审阅选择、接续 Long 与反馈事务
- 1. 文档确认规则
- 2–4. 批量装配、输入完整性与确认门禁
- 5. 专项核对
- 6. User-Facing ID Translation Rule
- 7–8. 一次性 PRD 审阅、结束回复

本文件是 Planning Document Mode 中批量草案装配、内部核对、定向修正和状态回写的唯一事实来源。

本文件不新增规划生命周期，不新增 Runtime 状态机，不替代 `03-planning-doc-responsibility.md`、`04-planning-format-spec.md`、`06-planning-capability-governance.md` 或 `07-planning-conversation-runtime.md`。

## 0. 从业务确认到开发

所有用户共用同一套批量生成、内部核对和交接准备流程。仅在 §7.1 全部通过、Long 尚未启动时，提供一次可选的整合 PRD 审阅。文档数量不改变用户交互次数。

### 业务确认与执行授权

按 00 §4 展示图和边界建议时，按 §0.1 绑定 execution_handoff_decision 候选，scope 包含图版本、建议编号与默认取舍、交付范围、是否委托技术细节、是否接续开发。用一句话说清后果，例如“同意图中流程和这四条处理方式后，我会按这个范围补齐技术文档并直接开发到本地可测。可以全部采用，也可以指出要改的编号，或先只做规划。”

按下文反馈事务记录实际答复，分别核对业务选择、技术委托和执行授权。仅认可流程、只改某一项、请求解释、沉默或预选值均不授权开发。已明确的授权无需重复询问。只改业务范围时重算分支，旧授权不得覆盖新增范围。将已采纳结论写回检查点，按 07 §9.1 回读、汇总、确认分支后才装配。仅要求准备开发交接时可形成 execution_ready 并停在交接，不自动执行。

### 内部核对与交接准备

按 §§1–5 一次生成适用草案，按依赖顺序内部核对。保留 00–15 体系，13 门禁通过后定稿、冻结并派生 14/15。只有必需设计资产、外部配置或无法代决的业务风险需要用户操作时才打断，集中说明具体缺口。禁止借专项检查展示整份文档。

### 技术审阅选择

在交接包已准备且通过 §7.1 后、进入 Long 准入检查前，仅对本人明确表示有开发经验（含可选 `user-interaction-profile` 返回的本人确认信号）的用户使用宿主 Agent 选择框（如 request_user_input_async）问一次：

> PRD 会汇总业务规则、接口、数据和验收条件，理解技术取舍需要开发经验。要在开发前看一次完整 PRD 吗？

- 跳过，按已确认范围继续
- 查看一次整合 PRD

绑定 technical_review_choice，等待实际答复。无选择框时使用同样的文字选项。已明确偏好时不再问。已知非开发者或经历未知时默认跳过，不追问职业、不根据术语推测身份。只做规划时不主动发起开发前审阅。用户明确要求查看时尊重其选择。

- 查看：按 §7 将整合 PRD 作为唯一审阅回复，等待一次整体反馈。不得另发技术总结、逐份确认或要求打开文件。
- 跳过：内部核对范围、授权和实际交接，直接按 §8 收尾，不输出 PRD，不创建人工确认记录。跳过审阅不授予开发权限。

### 接续 Long

Planning Handoff Complete 后，如果是已授权执行的 execution_ready，§8 的结束语只作进度提示。立即切换到已安装的 long-task-orchestrator，读取其 SKILL.md，以正式交接运行准入检查、执行所有获准且未完成的任务、自动验证并写出 Long Testing Handoff。不得只给启动指令或在首个任务后结束。达到 ready_for_local_test 后报告实际改动、验证结果与待验收项。缺少 Long、门禁失败或需外部操作时说明具体阻断和恢复点。planning_only、暂停或未授权执行时不启动 Long。不得自动验收、发布或部署。

### 0.1 待决事项

只在等待实际决定、设计资产、外部配置或审阅时，用 04 §1.2 的 active_interaction 绑定目标、范围、版本和下一步。流程与分支确认合用 execution_handoff_decision。内部文档检查不创建交互。普通解释和不改变结果的对话不进入反馈事务。

### 0.2 处理反馈

先核对目标和版本，更新真实事实来源后，合并保存结论和下一步。只有跨文件操作可能中断时才用 latest_feedback 暂存待应用的最小摘要和唯一编号，完成即清除。不得保存原始输入、重复应用或把旧回复转给新目标。范围不明只澄清受影响点。“继续”、请求解释和上传图片都不能代替明确确认。纠正只重建受影响内容。

## 1. 文档确认规则

核对当前路径、版本、上游事实、业务决策和适用门禁，通过后更新文档头部状态，批次结束同步清单，记录依据。不得伪造用户回复、代签设计资产或自行接受未决业务规则。缺少依据时只请求实际缺失的决定。收到专项反馈先按 §0.2 记录并应用，再继续内部核对。

## 2. Batch Draft Assembly And Sequential Confirmation Gate

Planning Document Mode 分为两个连续但不交错的阶段：先批量生成全部草案，再内部核对。

按 04 §1.2 记录批次与计划职责。一次按依赖生成适用的 00–12 和可选 13，核查路径、版本、引用与完整性，批量更新 generated_documents。内部队列从文档状态派生，不单独维护第二套进度或逐份写检查点。中断按 08 恢复。

- 13 草案可以随 00–12 一起批量生成，但此时只能是 `草案`；13 的 Task/Implementation/UI Execution Gate 仍在轮到 13 确认前基于已经确认的上游文档重新运行。
- 14、15 不参与初始批量草案生成；只在 13 已确认后自动派生。
- 遇到事实缺口先完成不受影响的部分，按 §3 集中处理阻断项。
- 初始批量允许 05 以 `planned / prompt_ready` ASSET 和 `blocked` Manifest 形成完整草案；这不允许跳过UI/UX 规则 11 §13 的必需资产确认，也不允许伪造实际图片路径或 `visual_confirmed` 状态。

内部核对规则：

- 用户纠正时先改真正拥有事实的文档；已生成但受影响的下游草案立即重建并提升 draft revision。
- 已确认文档若被上游纠正真实命中，状态改回 `草案` / document_status `reopened`；未受影响的已确认文档保持不变。
- 修正完成后从最早的 `reopened` 或 `draft` 文档继续，不重新批量生成全部文档。

## 3. 装配输入

只从已确认的业务图、边界决定、Planning Context、真实项目证据和适用的专项合同取材。按 03 查看本批职责的最小必填项，能自行核实的先核实。缺少会改变业务结果的事实时，集中说明影响和建议，保留已完成的草案。

## 4. 定稿检查

统一按 07 §11 校验，已通过且输入未变的检查直接复用。涉及 UI 时按 §5.1 和 `ui-ux-implementation` 校验实际设计资产，涉及持久化时按 13 校验数据合同，涉及外部依赖时按 06 和 §5.3 核对。13 仅在开发交接时定稿，冻结后按 02 走增量修订。

## 5. 专项核对

对确需用户参与的事项，说明实际影响。其余结论写入所属文档，选看 PRD 时统一提炼，不单独讲解。

### 5.1 05 Design Asset Collection Interaction Gate

仅在 05 确实需要设计资产时按 `ui-ux-implementation` 的 11 §13 收集与确认，按 08 §1 恢复。未变化且版本及适用范围有效的已确认资产直接复用。

### 5.2 数据库与任务

按 13 核对 06 和 09。区分已有证据、推荐值、用户确认和委托。未解决的依赖按阶段移交 12。技术取舍汇入可选 PRD，不逐份解释。

### 5.3 Second-Stage Execution Prerequisite Readiness Interaction

本 Gate 只在 `requires_execution_handoff: true` 时适用，首次在轮到 12 确认时进入；若用户暂缓、就绪证据失效或准备 13 时仍有 `before_long` 未就绪项，只针对这些项恢复同一交互，直到通过或用户暂停本期。它复用 12 的 `document / draft_confirmation`（已确认 12 时使用 `supplement`）交互目标、`latest_feedback` 事务和 12 中的 DEP；不新增配置 Runtime、环境台账、秘密文件或第二份依赖清单。

目标：在 Long 开始前，尽可能把必须由用户或外部方完成的环境、账号、外部工具、数据库资料、网络、回调、权限和秘密管理前提准备好，而不是等 Long 执行到一半才发现缺失。

本交互只更新 Planning 期间的同一 DEP 快照。`before_cloud_test` 与 `before_release` 在这里说明责任人、位置、最早阶段和安全验证方法，但不要求提前完成；进入下游后，实际状态分别写入 Testing 正式结果与项目发布/安全流程，并继续引用同一 DEP-ID，不回写 12。

唯一顺序：

```text
读取已确认 09/10 与当前 12 草案
-> 归并配置类 DEP，去重并保留上游合同引用
-> 区分 agent_provisionable_in_confirmed_task 与 user_or_external_prerequisite
-> 按 earliest_required_stage 分类 before_long / before_cloud_test / before_release
-> 对 before_long 的 user_or_external_prerequisite 生成集中安全配置引导
-> 先写 active_interaction 的当前 12 draft_confirmation 目标和 expected_user_action
-> 再向用户展示可执行步骤
-> 用户反馈后先写 latest_feedback，再更新同一 DEP 状态与脱敏证据引用
-> 未就绪项说明责任人、阻断范围和恢复条件
-> 重新计算 before_long 聚合就绪；12 可以确认真实阻断事实，13 不得确认执行就绪且不得准备 execution_ready Handoff，直到聚合结果通过
```

用户态每项必须按实际情况说明：

1. **要准备什么**：先用业务白话说明用途，必要术语用业务语言解释。
2. **为什么现在需要**：说明它会阻断哪个开发任务、启动验证或最小业务流程。
3. **在哪里配置**：只给项目已有配置入口、公开官方控制台路径、秘密管理渠道或负责人，不展示真实秘密位置和内容。
4. **怎么完成**：提供最短安全步骤；多个互不依赖的简单项可以同批给出，存在真实依赖时按顺序拆分。
5. **如何确认**：优先使用不显示值的存在性检查、项目公开示例键对照、受控连接/权限探针或用户“已在批准渠道配置”的明确反馈。
6. **完成后会怎样**：说明 Long 可以完成哪些范围；仍未就绪时明确只阻断什么。

安全边界：

- 禁止要求用户在聊天、规划文档、截图或 Runtime 中发送 Token、密码、私钥、Cookie、完整连接串、内网地址、生产账号或生产数据。
- 工具能够安全检查时，只检查键、文件、授权对象或资源是否存在以及目标进程是否具备读取路径，不读取、输出或持久化值；不能安全检查时接受用户的明确就绪确认，并标记 `user_confirmed_ready`，不得伪造 `ready_verified`。
- 需要用户登录外部控制台、授权第三方、创建付费资源、改变生产环境或提供敏感资料时，只提供指导并等待用户完成；Planning 不代替用户执行外部配置。
- 项目代码或已确认 TASK 能在 Long 内安全创建的本地容器、配置模板、测试替身或脚手架，不得变成用户前置动作；在 13 中作为正常 TASK 合同承接。
- 只在云端测试或发布前需要的项保留为精确 DEP 并移交对应阶段，不得为了提前完成 Planning 要求用户现在配置生产秘密，也不得把它们错误阻断 Long。

交互规则：

- 配置反馈属于当前 12 文档目标的 `supplement` 或 `correct`，不自动确认 12；全部需要的反馈应用并回读后，才继续内部核对 12。
- 用户不理解时先解释业务影响和推荐路径；用户有明确技术方案时，以不违反安全和已确认业务合同的当前反馈为准。
- 用户选择暂不完成 `before_long` 项时，12 保持可确认的依赖事实，但 Planning 不得准备 `execution_ready` Handoff；应说明恢复所需的一个下一步，而不是把阻断转移给 Long。
- 12 已确认后才收到“已配置”反馈时，必须把确认目标临时切回同一 12 的 `supplement`，先持久化反馈并更新 DEP/聚合结果，再重新派生受影响的 13 草案；不得修改聊天记忆后直接放行 13，也不得要求用户重新确认未变化的全部 12 内容。
- `before_long` 状态只能来自项目脱敏证据或用户明确反馈；“文档中已经写了配置要求”“存在 `.env.example`”“代码里有读取逻辑”都不等于已经配置完成。

## 6. 用户表达

用用户看得见的动作、结果和风险代替内部编号。必要追溯信息在末尾提供。

## 7. Long 前的一次性 PRD 审阅

### 7.1 进入条件与状态

必须明确区分：

```text
Planning Context COMPLETE
!= 正式文档已经全部生成
!= 13 已确认
!= 14/15 框架已经生成
!= Planning 已真正结束
```

只有满足当前 Handoff 分支的进入条件后，才能提供整合 PRD。

共同条件：

- 本期所有实际装配文档已经生成并确认。
- `assembled_documents` 已基于真实路径生成。
- `handoff_role_mapping` 已基于真实路径生成，正式 Handoff 已准备但尚未标记 Complete。
- Handoff Branch Consistency Check 已通过；Planning Context、本期 `current-interaction.yaml` 恢复镜像、Document Assembly Plan 与 Handoff 的 `requires_execution_handoff / handoff_type` 一致，前三者的 `decision_status` 均为 `confirmed`。

当 `requires_execution_handoff: true`：

- Handoff 标记为 `execution_ready`。
- 13 已确认，14/15 已派生且 Execution and Acceptance Framework Derivation Gate 已通过。
- Task Contract Gate、Implementation Naming Gate、Implementation Contract Completeness Gate 已通过。
- Execution Prerequisite Readiness Gate 已通过。
- Handoff 已包含 `execution_constraints`，且不存在 P0 `blocking_open` 参数。
- Handoff 的 `execution_prerequisite_readiness.before_long_status` 为 `passed`，不存在需要用户或外部方在 Long 前完成却仍未就绪的 DEP。

当 `requires_execution_handoff: false`：

- Handoff 标记为 `planning_only`。
- Handoff 不包含 13、14、15 对应职责，也不包含针对代码实现的 `execution_constraints` 或 `execution_prerequisite_readiness`。
- 不存在阻断本期规划结束的 OPEN。
- 不要求 13、14、15 或实现类 Gate。

仅在用户选择查看后、输出 PRD 前写入：

```yaml
active_interaction:
  target_type: final_summary
  target_id: current_phase_final_summary
  stage: final_summary_confirmation
  version: <本次总结版本>
  scope: 本期最终业务理解与边界
  expected_user_action: confirm_or_correct
  next_step: planning_close

planning_status: awaiting_final_summary_confirmation
```

最后整体确认前，禁止把规划结束、完成交接或开始开发描述为已经发生的事实，例如“本期规划已结束”“规划已完成”“Plan 已完成”“已完成交接”或“现在已经可以直接开发”。允许明确的条件式未来表达：“确认后，本期规划正式结束。”所有分支都只能使用未来时或待确认状态。

### 7.2 汇总事实边界

最终总结只汇总已确认文档，不是新的 SoT，不得自行增加、改变或偷偷修正规则。根据本期实际内容动态装配，至少覆盖会影响本期成果使用方式或后续开发方向的内容：

- 本期为什么做、最终解决什么、用户实际怎么使用。
- 主要角色分别做什么，核心流程从哪里开始、到哪里结束。
- 关键业务判断、数据与权限边界、谁不能操作。
- 哪些数据只能由系统判断。
- 哪些旧入口、旧流程、旧审批、旧对象绝不能再影响新流程。
- 页面与交互的核心要求。
- 外部能力已确认到什么程度，哪些仍需真实环境验证。
- 测试必须重点证明什么，发布前必须满足什么。
- 当前仍存在但不阻断对应分支结束的依赖，以及本期明确不做什么。
- `execution_ready` 说明下一阶段由谁承接、开发过程在哪里记录实际改动，以及测试与验收过程在哪里记录真实环境、验收与发布判断；同时说明 14/15 框架生成不代表开发、测试、验收或发布完成。
- `planning_only` 说明本期成果如何使用、适用范围和后续何时需要重新进入开发规划；不得暗示已经形成开发执行任务。

用户态以业务白话为主，不以 Planning、FLOW、STATE、API、PERM、CAP、TASK、Gate、Handoff、SoT、Runtime、编号或矩阵作为主要表达。必要文件路径与编号只能放在末尾“相关文件”区域作为追溯信息。

### 7.3 一次整合回复

用一条聊天消息输出《本期产品需求文档（PRD）》。按业务旅程合并 §7.2 的适用结论，删除重复内容，不按文件编号串讲，不新建 PRD 文件。

1. 目标与范围。解决谁的什么问题，成功标准和明确不做的内容。
2. 使用流程。引用已确认的图，串起角色、入口、关键动作、状态变化和终点。
3. 关键规则。用“触发条件 → 系统行为 → 用户可见结果”说明权限、异常与恢复。
4. 实现约束。提炼影响取舍的数据、接口、兼容性、依赖和风险，标明尚待验证的假设。
5. 验收与交付。列出可验证的场景、通过条件和下一步，区分交接与实际执行。

末尾只问一次是否按这份范围继续或需要调整。已授权执行时说明确认后将直接开发，未授权时说明实际停止位置。该消息替代最终总结。

### 7.4 纠正与恢复

按 §0.2 记录反馈。用户确认后进入 §8。用户纠正时更新事实来源，冻结后的变动按 Change Set 处理，重建受影响的下游和交接并重新校验。更新交互版本，只反馈差异和需决定的变化，不得重发整篇 PRD，不再弹出选择框或回到单文档确认。未确认变更不得自动进入开发。

## 8. 正式结束与交接

```text
清空 current-interaction.yaml 中的待处理反馈
-> planning_status: planning_handoff_complete
-> 正式标记 Planning Handoff Complete
-> 以该状态表示 PLANNING_COMPLETE，不另写日志
```

结束后按 §0 接续。已授权开发时直接切换 Long，不再输出第二份总结。仅交接或仅规划时用一句话说明实际交付和停止位置。

14、15 等专业文件名和编号只放在末尾“相关文件”区域。禁止只回复“已完成”，也禁止两种 Handoff 都统一回复“下一步进入开发执行”。
