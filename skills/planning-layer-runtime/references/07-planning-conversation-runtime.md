# Planning Conversation Runtime

按任务读取。新规划用 §§1–2 和 00。准备正式文档用 §9、§10 和 10。文档定稿时按 §11 检查适用项。执行或测试回流用 §9.2，发布后用 §9.3。只有关键决策或冻结后变更需要 §12。

## 1. 运行模式

先按 09 识别执行边界。明确只讨论时按 SKILL.md 的简案直接答复。已有期次、反馈或评审先按 08 恢复。新增业务需求走 00 §4，初稿可以带假设。只做解释、查阅已有文档时不启动新期次。

## 2. 项目现状与需求池

按入口绑定路径，按需读取项目与环境档案。优先查当前基线和直接相关项目证据。新项目以核实过的空白起点为准。旧项目区分生产、已开发未发布、已验收未发布和目标。涉及前端时明确继承或改变哪些体验。缺失或冲突时先核实受影响的事实，不能从旧计划推断已经上线。

从公共 project.md 复用 deployment_identity 和 runtime_observation。不保存原始日志，不得改变第一阶段问法。已有脱敏摘要只供 09 架构/容量、11 运行验证、12 风险和 13 任务边界参考，不能代替本期实测。

### 2.3 Project Current State Gate

在正式装配前确认本次变化与真实起点一致，关键旧入口、对象与数据来源可识别。涉及前端时引用当前基线，避免重复建档。

### 2.4 Requirement Pool Intake Gate

非首次规划只展开与当前需求相关的条目。按 04 §1.3 处理相同、冲突与无关项。延期确认后即时写入，纳入本期后消费对应条目，其他内容保持原样。

## 3. 业务评审

由 00 统一负责调查、出图和推演。收到明确选择后，按 10 §0 更新范围与授权。只在有实质分歧时说明影响并请求决定。禁止把内部规则、检查列表或文档队列逐项抛给用户。

## 9. Planning Context

Conversation Mode 最终输出 Planning Context：

```text
当前项目状态：
当前前端体验基线：
目标：
范围：
角色：
权限：
数据：
流程：
FLOW：
旧流程/历史对象边界：
功能：
UI/交互：
能力：
测试：
风险：
验收：
待确认项：
调研事实与来源：
Requirement Pool 相关引用：
涉及文档：
执行交接判断：
  execution_handoff_decision:
    requires_execution_handoff:
    handoff_type:
    decision_basis:
    decision_source:
    decision_status:
```

规则：

- Planning Context 是 Document Mode 的输入。
- Planning Context 不替代正式 SoT 文档。
- 待确认项必须保留来源和影响范围。
- 当前项目状态必须区分生产当前、已开发未发布、已验收未发布和计划目标。
- 涉及 UI 时，当前前端体验基线必须引用 `PROJECT-CURRENT-BASELINE.md` 的当前事实和权威来源，不复制设计资产。
- FLOW 只记录 Planning Conversation 已确认或待确认的业务旅程，不替代 01 的正式 Flow Contract。
- 已确认延期需求必须立即写入 `<requirement_pool_path>`；Planning Context 只保存与本期讨论有关的 `<requirement_pool_path>#POOL-ID` 引用，不复制需求正文。不得为记录延期项提前生成 13、14、15。
- Planning Context 必须从 `discovery_checkpoint` 汇总；关键决定未保存、存在未应用反馈或检查点无法回读时不得标记 COMPLETE。
- Planning Context 只纳入与本期结论有关的最小调研事实、来源、版本或检查时间；不得复制网页正文、搜索过程或未经确认的功能候选。客观证据可支持事实，业务适用性与范围仍须按 Discovery 规则确认。
- `execution_handoff_decision` 属于现有 Planning Context，不新增第二套 Planning Context、Runtime 文件、日志或状态机。
- `requires_execution_handoff` 只允许 `true` 或 `false`；`handoff_type` 必须分别对应 `execution_ready` 或 `planning_only`。
- `decision_source` 只记录实际来源：`user_confirmation`、`confirmed_planning_context`、`document_assembly_requirement`；可按实际情况记录一项或多项。
- `decision_status` 只允许 `candidate` 或 `confirmed`。进入 Planning Document Mode 前必须为 `confirmed`。
- `decision_basis` 必须说明为什么存在或不存在后续工程执行任务，不得只记录 S/M/L 或文档数量。
- 在向用户发出执行交接分支确认问题前，必须先按 `04` 在本期 `current-interaction.yaml` 写入候选镜像，并按 `10` 绑定 `execution_handoff_decision` 交互目标；用户反馈记录、校验和应用完成后，再同步写入 `decision_status: confirmed`。
- 如果本期目录尚未合法确定，保持 Planning Conversation，不得把候选或已确认分支暂存到 Skill、`.runtime/planning-layer-runtime/`、项目根目录或其他期次目录。
- 现有 Document Assembly Plan 必须同步保存同一份 `execution_handoff_decision` 字段和值；Planning Context 是权威来源，Document Assembly Plan 不得独立改写或形成第二个分支结论。
- 当前仍无法判断是否需要工程执行时，Planning Context 必须保持 `INCOMPLETE`，不得生成 Document Assembly Plan 或进入 Planning Document Mode。

### 9.1 Planning Handoff Package

用 00 §4 的同一次业务评审确认交付去向，按 10 §0 绑定分支和授权，已确认的选择不再询问。核对 00 §8、项目当前事实及高风险事项后，汇总并回读本期检查点，标记 compiled_into_planning_context。分支 confirmed 且一致后才可标记 Planning Context COMPLETE 并形成装配计划。实际路径和角色映射在文档真实生成后建立。

不得先进入 Planning Document Mode，再根据是否生成了 13、当前文件数量或压缩后的聊天摘要反向猜测分支。

正式 Handoff 的准备与完成链路：

`requires_execution_handoff` 不得只根据 S/M/L 判断。以下任一条件成立时必须为 `true`，且 `handoff_type` 必须为 `execution_ready`：

- 用户明确要求规划完成后执行开发。
- 本期需要新增或修改代码。
- 本期需要新增或修改接口。
- 本期需要新增或修改数据库。
- 本期需要新增或修改正式页面或交互实现。
- 本期需要接入外部能力。
- 本期需要执行数据迁移。
- 本期需要修改部署、配置或发布资产。
- 本期存在必须由后续执行方完成的其他工程任务。
- 本期需要生成 14、15 作为后续执行和验收承载。

只有以下条件全部满足时，才允许 `requires_execution_handoff: false` 且 `handoff_type: planning_only`：

- 本期成果只停留在规划、决策、评审或文档层。
- 当前不产生任何工程执行任务。
- 用户没有要求规划后直接开发。
- 不需要生成开发任务合同。
- 不需要 14、15 承载执行和验收。

禁止出现“需要开发，但因为任务简单所以 `requires_execution_handoff: false`”。

#### execution_handoff_decision 变更

后续用户修改目标或范围并导致分支变化时，必须先按 `10-planning-document-interaction-runtime.md` 记录并应用用户反馈，再回写 Planning Context；失效传播复用 `08-planning-recovery-runtime.md`，不得静默覆盖已确认结论。

`planning_only -> execution_ready`：

```text
记录并应用用户反馈
-> 回写 Planning Context
-> 同步本期 current-interaction.yaml 的 execution_handoff_decision
-> 使旧 Document Assembly Plan、Handoff 与最终总结失效
-> requires_execution_handoff: true
-> handoff_type: execution_ready
-> decision_status: confirmed
-> 重新评估 Document Assembly Plan
-> 批量生成全部新增或受影响草案并更新 generated_documents
-> 内部核对新增或 reopened 草案，保留未受影响的已确认状态
-> 轮到 13 时运行三个 Gate 与适用的 UI/UX Execution Readiness Gate
-> 确认 13
-> 派生 14/15
-> 重建 assembled_documents、handoff_role_mapping 与 Handoff
```

不得直接把原 `planning_only` Handoff 交给开发执行。

`execution_ready -> planning_only` 只有用户明确取消本期全部工程执行任务时才允许。必须记录并应用反馈、回写 Planning Context、同步本期 `current-interaction.yaml`、使旧 Document Assembly Plan / Handoff / 最终总结失效、重新生成 Document Assembly Plan，并按 `08` 传播原 13/14/15 计划或文档失效；当前 Handoff 不得继续包含这些职责。

#### 分支 A：execution_ready

适用条件：Planning Context 中已确认 `requires_execution_handoff: true` 且 `handoff_type: execution_ready`。Document Assembly Plan 包含 `Development Landing Checklist` 是该结论的结果，不得反向作为猜测分支的依据。

```text
Planning Context COMPLETE
-> 进入 Planning Document Mode
-> 按动态装配与依赖顺序一次性生成全部适用 00–13 草案并批量更新 generated_documents
-> 批量草案跨文档校验通过后，按 10 §0 依次核对；修正时只重建受影响草案
-> 所有被 13 引用的上游 SoT 已生成并确认
-> 12 已确认
-> 轮到已批量生成的 13 草案
-> 存在 UI TASK 时运行 UI/UX Execution Readiness Gate
-> Task Contract Gate
-> Implementation Naming Gate
-> Implementation Contract Completeness Gate
-> Execution Prerequisite Readiness Gate
-> 按 10 §0 内部核对 13
-> 回写 13 状态：已确认
-> 冻结 Planning Execution Baseline
-> 自动生成 14、15 框架
-> Execution and Acceptance Framework Derivation Gate 通过
-> 汇总实际已生成的 assembled_documents
-> 基于真实路径生成 handoff_role_mapping
-> 生成包含 execution_constraints 与 incremental_execution_contract 的 execution_ready Handoff Package（prepared）
-> 按 10 §0 完成核对，仅选看 PRD 时按 §7 绑定并应用整体反馈
-> 清理 current-interaction 中的待处理原文
-> Planning Handoff Complete
-> 以 planning_handoff_complete 表示 PLANNING_COMPLETE
```

本分支必须满足：13 已确认；Planning Execution Baseline 已冻结；14、15 已派生；三个 13 Gate 与 Execution Prerequisite Readiness Gate 已通过；Handoff 包含 `execution_constraints`、`execution_prerequisite_readiness` 与 `incremental_execution_contract`；P0 TASK 不存在 `blocking_open`，也不存在用户或外部方必须在 Long 前完成却仍未就绪的配置类 DEP。

#### 分支 B：planning_only

适用条件：Planning Context 中已确认 `requires_execution_handoff: false` 且 `handoff_type: planning_only`；本期只进行需求、流程、规则、UI、架构、能力选型、风险或其他规划确认，当前没有需要交给执行层的开发任务合同。

```text
Planning Context COMPLETE
-> 进入 Planning Document Mode
-> 按动态装配与依赖顺序一次性生成全部适用草案并批量更新 generated_documents
-> 批量草案跨文档校验通过后，按 10 §0 依次核对；修正时只重建受影响草案
-> 所有实际装配文档均已确认
-> 汇总实际 assembled_documents
-> 基于真实路径生成 handoff_role_mapping
-> Handoff 只包含本期真实存在且适用的职责
-> 生成 planning_only Handoff Package（prepared）
-> 按 10 §0 完成核对，仅选看 PRD 时按 §7 绑定并应用整体反馈
-> 清理 current-interaction 中的待处理原文
-> Planning Handoff Complete
-> 以 planning_handoff_complete 表示 PLANNING_COMPLETE
```

本分支：

- 不要求生成 12，除非本期实际存在风险、依赖或待确认事项需要 12 承载。
- 不生成 13、14、15。
- 不运行 Task Contract Gate、Implementation Naming Gate、Implementation Contract Completeness Gate、Execution Prerequisite Readiness Gate 或 Execution and Acceptance Framework Derivation Gate。
- Handoff 不包含 `Development Landing Checklist`、`Execution and Integration Record`、`Acceptance and Retrospective Record`，也不包含针对代码执行的 `execution_constraints` 或 `execution_prerequisite_readiness`。
- 本期产生延期需求时，Handoff 只保留 `<requirement_pool_path>#POOL-ID` 引用；不得复制需求正文或为此生成 13、14、15。
- 如果本期结论需要交给开发执行，即使变更很小，也必须改走分支 A。

用途：

```text
execution_ready：Planning Runtime → 后续执行承接方 → 后续测试与验收承接方
planning_only：Planning Runtime → 本期规划结论的实际使用方
```

Handoff Package 格式：

```yaml
handoff_type: <planning_only | execution_ready>
requires_execution_handoff: <true | false>
deferred_requirement_refs:
  requirement_pool_path: <本期存在延期项时填写真实路径>
  pool_ids: []

# Handoff Package 的完整结构、分支条件和生成规则由本节维护
# frontend_experience_binding 的基础字段以 04、执行级精确绑定以 <ui-ux-implementation>/references/11-planning-ui-ux-execution-contract.md 为格式来源
frontend_experience_binding: <UI 适用时按 04 + 11 填写真实 05 路径、Manifest、Prompt/PAGE/UI-MOD/UX-SCN/ASSET revision 与 TEST；不适用时 applicable: false>

# 以下字段仅 execution_ready / requires_execution_handoff: true 时生成
planning_baseline_revision: <Planning Execution Baseline revision>
# 首次 execution_ready 省略；增量 execution_ready 必填
active_change_revision: <active Change Set revision>

execution_constraints:
  planning_ids_are_trace_only: true
  stable_business_naming_required: true
  phase_based_implementation_names_forbidden: true
  existing_business_domain_preflight_required: true
  new_business_module_requires_architecture_basis: true
  data_domain_isolation_does_not_imply_phase_namespace: true

execution_prerequisite_readiness:
  contract_refs:
    architecture_and_database: [<09 architecture/database contract path and anchor>]
    capabilities: []
    dependencies: []
  before_long_status: passed
  ready_evidence_refs: []
  before_cloud_test_dependency_refs: []
  before_release_dependency_refs: []
  unresolved_before_long: []

incremental_execution_contract:
  planning_baseline_revision:
  # 仅增量 execution_ready 时生成；首次 execution_ready 必须省略
  active_change_revision:
  execute_only: []
  resume_only: []
  reexecute_affected_part: []
  context_only: []
  completed_locked: []
  cancelled: []
  prohibited_actions:
    - 不得重新执行 completed_locked TASK
    - 不得重建未受影响模块
    - 不得修改未受影响接口、状态、数据和权限
    - 不得重新命名现有稳定业务概念
    - 不得重新生成已有数据结构
    - 不得重新设计已确认且未受影响的 UI
    - 不得把 context_only TASK 当作待执行任务

handoff_role_mapping:
  - role: UI/UX Design
    path: <本期实际生成 05 时填写真实路径>
  - role: Capability Governance
    path: <真实已生成路径>
  - role: Test and Acceptance Plan
    path: <真实已生成路径>
  - role: Risk, Dependency, and Open Questions
    path: <真实已生成路径>
  - role: Development Landing Checklist
    path: <真实已生成路径>
  - role: Execution and Integration Record
    path: <真实已生成路径>
    framework_status: planned_and_created
  - role: Acceptance and Retrospective Record
    path: <真实已生成路径>
    framework_status: planned_and_created
```

Handoff Branch Consistency Check 属于既有 Handoff 准备过程，不新增独立 Gate 文件、Runtime 或状态机。正式 Handoff 生成前必须检查：

```text
Planning Context.execution_handoff_decision.requires_execution_handoff
= current-interaction.yaml.execution_handoff_decision.requires_execution_handoff
= Document Assembly Plan.execution_handoff_decision.requires_execution_handoff
= Handoff.requires_execution_handoff

Planning Context.execution_handoff_decision.handoff_type
= current-interaction.yaml.execution_handoff_decision.handoff_type
= Document Assembly Plan.execution_handoff_decision.handoff_type
= Handoff.handoff_type

Planning Context.execution_handoff_decision.decision_status
= current-interaction.yaml.execution_handoff_decision.decision_status
= Document Assembly Plan.execution_handoff_decision.decision_status
= confirmed
```

`execution_ready` 必须同时满足：Planning Context 的决策状态为 `confirmed` 且分支为 `true / execution_ready`；13 已确认；Planning Execution Baseline 已冻结；14、15 已派生；三个 13 Gate 与 Execution Prerequisite Readiness Gate 已通过；Handoff 包含合法 `planning_baseline_revision`、`execution_constraints`、`execution_prerequisite_readiness` 与 `incremental_execution_contract`。`contract_refs.architecture_and_database` 至少引用一项已确认的 09 架构/数据库合同，其他集合按适用性填写；`ready_evidence_refs` 字段必须存在，存在 before-long DEP 时不得为空且每项必须解析到脱敏持久化证据。`before_long_status` 必须为 `passed` 且 `unresolved_before_long: []`。首次 execution_ready 的顶层和 `incremental_execution_contract` 内都必须省略 `active_change_revision`，不得写空字符串、`null`、`unknown`、`not_applicable`、空键或虚构 revision；两处 `planning_baseline_revision` 必须正常存在。增量 execution_ready 的顶层与 `incremental_execution_contract` 内都必须包含合法 `active_change_revision`。

`planning_only` 必须同时满足：Planning Context 的决策状态为 `confirmed` 且分支为 `false / planning_only`；当前不生成或不承接 13、14、15；Handoff 必须省略 `planning_baseline_revision`、`active_change_revision`、`execution_constraints`、`execution_prerequisite_readiness` 与 `incremental_execution_contract`。禁止用空字符串、`null`、`unknown`、`not_applicable` 或虚构 revision 占位。

active Change revision 一致性检查：

```text
首次 execution_ready：
Handoff.active_change_revision
和 Handoff.incremental_execution_contract.active_change_revision
必须同时不存在

增量 execution_ready：
Handoff.active_change_revision
= Handoff.incremental_execution_contract.active_change_revision
= current-interaction.yaml.active_change.change_revision
= active_change.decision_ref 指向的 Change Set.change_revision
```

首次 execution_ready 任一位置出现 `active_change_revision`，或增量 execution_ready 任一位置缺失、冲突、使用空值或虚构占位时，不得生成正式 Handoff，不得进入最终人话总结确认，也不得标记 Planning Handoff Complete。

只强制逐项比较 `requires_execution_handoff`、`handoff_type`、`decision_status`；Handoff 不必完整复制 `decision_basis` 与 `decision_source`，但不得语义冲突。任一不一致时，不得生成或确认正式 Handoff，不得进入最终总结；必须回到 Planning Context 与本期恢复镜像修正，再重建 Document Assembly Plan。

规则：

- 使用职责名。
- 不使用固定编号。
- 必须使用实际路径。
- 必须来自本次 Planning Runtime 的正式输出。
- 上述 YAML 只表达允许的职责名；实际 Handoff 只能列出本期真实已生成且适用的 role。
- 本期实际生成 05 时，无论 `planning_only` 还是 `execution_ready`，`handoff_role_mapping` 都必须包含 `UI/UX Design` 的真实路径；未生成 05 时不得输出空占位 role。
- Handoff 不得包含尚未生成的文档、空占位路径、假设路径或未适用职责。
- `deferred_requirement_refs` 只在本期新增或引用延期项时出现，只包含真实 `<requirement_pool_path>` 与 `POOL-ID`；不得复制需求摘要、状态或消费规则。
- `handoff_type: execution_ready` 必须具备 13、14、15、Planning Execution Baseline revision、`execution_constraints`、`execution_prerequisite_readiness` 与 `incremental_execution_contract`，且 Task Contract Gate、Implementation Naming Gate、Implementation Contract Completeness Gate、Execution Prerequisite Readiness Gate 与 Execution and Acceptance Framework Derivation Gate 均已通过。
- `execution_prerequisite_readiness` 只保存 09/10 合同引用、12 当前有效 DEP 引用和 Planning 聚合就绪结果，不复制配置步骤、秘密值或完整依赖正文。`before_long_status: passed` 只允许全部当前有效的 `before_long` 配置类 DEP 为 `ready_verified | user_confirmed_ready | not_applicable`；云端测试或发布前才需要的当前有效 DEP 分别进入对应 refs。`superseded` DEP 必须先沿 `superseded_by` 解析，不得进入当前 refs 或聚合。下游必须从 DEP ref 读取 Planning 快照，并在自己的正式 Runtime 中记录实际核验结果，不得把 Handoff ref 解释成已就绪。
- 首次 `execution_ready` 在顶层与 `incremental_execution_contract` 内同时省略 `active_change_revision`；增量 `execution_ready` 两处必须包含完全一致的合法 active Change Set revision，并与 `current-interaction.yaml.active_change.change_revision` 及 `decision_ref` 指向的 Change Set revision 一致。任何分支都不得生成空键或伪造 revision。
- `handoff_type: planning_only` 禁止包含 Development Landing Checklist、Execution and Integration Record、Acceptance and Retrospective Record、`planning_baseline_revision`、`active_change_revision`、`execution_constraints`、`execution_prerequisite_readiness` 与 `incremental_execution_contract`；允许包含本期实际生成的 Requirement and Scope、Business Domain、UI/UX Design、Architecture Decision、Capability Governance、Test and Acceptance Plan、Risk, Dependency, and Open Questions 等职责。
- 只有本期存在并已生成 13 时，Handoff 才可包含 `Development Landing Checklist`、`Execution and Integration Record`、`Acceptance and Retrospective Record`。
- 只有 14、15 自动派生完成且 Execution and Acceptance Framework Derivation Gate 通过后，才可以写入 `framework_status: planned_and_created`。
- 存在 UI TASK 时，Handoff 必须包含 `applicable: true` 的完整 `frontend_experience_binding`，并且 05 `design_delivery_manifest`、13 `frontend_contract_binding` 与 Handoff 的设计文档路径、合同版本、Prompt/PAGE/UI-MOD/UX-SCN/ASSET ID 和 revision、TEST-ID 完全一致。
- Handoff `confirmed_design_assets` 只能列出真实存在、用户已确认且状态为 `visual_confirmed` 的同 revision 资产；缺少路径、确认来源或 revision 时不得准备 execution-ready Handoff。
- `Execution and Integration Record.framework_status: planned_and_created` 只表示 14 已由 planning skill 创建执行记录框架和待填写位置，不代表实际执行事实。
- `Acceptance and Retrospective Record.framework_status: planned_and_created` 只表示 15 已由 planning skill 创建验收与复盘框架和待填写位置，不代表实际验收或发布事实。
- Handoff 只定义 planning skill 的输出事实，不定义或修改任何其他 skill 的内部职责、运行方式或文件维护逻辑。
- 后续承接方禁止通过编号猜测文件。
- 未生成 Handoff Package 时，不得进入最终人话总结确认。
- Handoff Package 已生成但尚未按 10 §0 完成最终核对时，只能标记为 `prepared`，不得标记 Planning Handoff Complete。
- 最终核对（委托或人工）未完成时，不得将 planning 标记为完成交接。
- 最终总结输出前未持久化 `final_summary_confirmation` 目标时，不得询问用户确认。
- `execution_constraints` 仅在 `requires_execution_handoff: true` 时必须随正式 Handoff 输出，且不得复制整份 09 或 13。
- 首次执行时，所有正常 Ready TASK 进入 `execute_only`。
- 增量执行时，`executable_tasks + carried_forward_pending_tasks -> execute_only`；`reopened_tasks` 按合同分别进入 `resume_only` 或 `reexecute_affected_part`；正在执行且未受影响的原基线 TASK 进入 `resume_only`；`context_only_tasks -> context_only`；`completed_unchanged_tasks` 与已完成的 `prohibited_rerun_tasks -> completed_locked`；明确取消或 superseded TASK 进入 `cancelled`。
- 增量 Handoff 必须覆盖原 Planning Execution Baseline 中所有仍有效 TASK。未受影响、尚未开始但仍需完成的 TASK 必须作为 carried-forward pending 进入 `execute_only`，不得丢失或降为 `context_only`。
- `execution_ready` Handoff 必须明确 Planning Execution Baseline revision；增量 execution_ready 还必须明确 active Change Set revision，首次 execution_ready 必须省略该字段。`planning_only` 两者都省略；不得把完整 13 解释为全部重新执行。
- 存在 UI TASK 或前端体验变化时必须填写 `frontend_experience_binding`；其 `style_mode`、基线、参考页面、现有组件、允许扩展、禁止重定义、已确认资产和一致性 TEST 必须与 05、09、11、13 一致。
- 执行承接方必须把 Planning ID 映射为稳定业务概念，不得把 TASK、FLOW、DOMAIN、API、PERM 等追踪 ID 机械转换为代码、数据库、API 或权限命名。
- 执行前必须优先核实现有稳定业务域能否承接；准备新建期次、Sprint、阶段或版本命名的实现资产时必须停止，并作为架构偏差回写 Planning。
- 新建长期业务模块必须具备 09 的架构依据；数据域隔离不得解释为期次物理命名空间。
- 上述内容只是 Planning 输出的实现边界，不定义或修改后续执行 Skill 的内部运行方式。
- `execution_ready` 只有在三个 13 Gate 与 Execution Prerequisite Readiness Gate 均通过、执行基线已冻结、`execution_constraints`、`execution_prerequisite_readiness` 与 `incremental_execution_contract` 已写入 Handoff、P0 参数不存在 `blocking_open` 且 Long 前配置类 DEP 无未就绪项时，才允许持久化最终总结确认目标并进入最终总结确认；`planning_only` 按本期实际装配文档与真实路径检查，不要求实现类 Gate 或执行合同。

#### Incremental Handoff Completeness Gate

生成增量 Handoff 前必须检查，不新增独立 Runtime、文件或状态机：

1. 原 Planning Execution Baseline 中每个 active TASK 都在 Handoff 六个队列中唯一归类；对新增 TASK 再以当前有效 13 补充校验。
2. `executable_tasks`、`reopened_tasks` 与新增/受影响 TASK 必须和 active Change Set 一致。
3. `carried_forward_pending_tasks` 全部进入 `execute_only`，没有进入 `context_only`。
4. completed TASK 只能进入 `completed_locked` 或 `cancelled`，不得 execute。
5. superseded TASK 不得进入 `execute_only`、`resume_only` 或 `reexecute_affected_part`。
6. `context_only` TASK 不得同时进入任何执行队列。
7. Handoff 不得包含当前有效 13 中不存在的 TASK。
8. Handoff 不得遗漏原基线中仍需执行的 TASK。
9. Recovery Output 与 Change Set 不一致时，不得扩大范围。
10. UI TASK 的 `frontend_experience_binding` 完整且通过一致性检查。

集合完整性：

```text
原 Baseline active TASK
= (execute_only + resume_only + reexecute_affected_part + context_only + completed_locked + cancelled)
  与原 Baseline TASK 的交集

当前有效 13 中应交接的 TASK
= execute_only + resume_only + reexecute_affected_part + context_only + completed_locked + cancelled
```

六个队列必须两两互斥。同一 TASK 未分类、重复分类、被遗漏或进入错误队列时，不得生成增量 Handoff，不得进入最终人话总结确认，也不得标记 Planning Handoff Complete。

正式文档真实生成后，才能加入：

```yaml
assembled_documents:

- role:
  path:
  reason:
```

示例：

```yaml
assembled_documents:

- role: Capability Governance
  path: <phase_planning_directory>/10-外部能力与集成治理.md
  reason: external_location_sdk

- role: Development Landing Checklist
  path: <phase_planning_directory>/13-开发任务拆分与落地清单.md
  reason: implementation_required
```

Document Assembly 原则：

- Document Assembly 必须按需求特征动态装配。
- 禁止默认生成全量文档。
- 内部影响评估为局部或业务链路影响时，只允许生成必要文档。
- 内部影响评估显示需要完整业务规划时，才允许完整文档链。
- Document Assembly 必须显式判断 `requires_execution_handoff`；该值不得只由 S/M/L 决定。
- Document Assembly Plan 必须直接读取 Planning Context 中 `decision_status: confirmed` 的 `execution_handoff_decision`；不得重新判断或覆盖该结论。
- Document Assembly Plan 中保存的 `execution_handoff_decision` 必须与 Planning Context 逐字段一致；不一致时不得进入 Planning Document Mode。
- Document Assembly Plan 生成后，必须把最小装配进度同步到本期 `current-interaction.yaml.document_assembly`；记录 `batch_revision`、职责、每份真实草案路径与 revision、批量生成状态、装配状态和必要阻断项，不复制正式文档正文、完整装配结果或 Handoff。
- `requires_execution_handoff: true` 时必须装配 13 并执行 `execution_ready` 分支；`requires_execution_handoff: false` 时不装配 13/14/15 并执行 `planning_only` 分支。
- 只要装配 13，就必须同时装配并确认 11、12，以及所有被 TASK 引用的上游 SoT。
- 初始批量生成可以先生成 13 草案以完成全链路引用检查，但 13 必须保持 `草案`，直到引用的上游 SoT 全部确认且 13 的全部 Gate 重新通过。
- 15 不得作为可独立装配的孤立文档；只能由已确认的 13 连同 14 一起自动派生。
- `assembled_documents` 只能包含已经真实生成的文档路径，不得伪造路径。
- `handoff_role_mapping` 只能在所有实际装配文档完成后生成，且必须只使用真实路径。
- Planning Context COMPLETE 阶段只能记录装配计划，不得写入正式 `assembled_documents` 或正式 `handoff_role_mapping`。
- 13 已确认、14/15 框架已生成、`assembled_documents` 与 `handoff_role_mapping` 已准备，都不等于 Planning 已真正结束。
- 冻结后的 Document Assembly 必须直接使用 active Change Set 与 Recovery Output 的受影响列表；只重建受影响且尚未填写真实事实的内容，未受影响文档保持确认状态。

低熵原则：

- Handoff 只是 Planning Runtime 的最终输出。
- Handoff 不是新的 Runtime 系统。
- 优先复用现有结构。
- 禁止为了 Runtime 交接新增长期 Runtime 结构。

### 9.2 Execution/Test Change Triage 与期内范围扩展

#### Execution/Test Change Triage Gate

开发、联调、测试或验收阶段发现问题或新增需求时，必须先分类，不能直接改代码、改规划或触发整套 Recovery。判定字段以 `04-planning-format-spec.md` 的 `change_decision` 为唯一格式来源。

分类只允许：

```text
implementation_defect
test_defect
planning_gap
requirement_change
design_drift
deferred_improvement
```

处理：

- `implementation_defect`：当前规划仍正确，`fix_in_execution`；不重新打开 01–13。按 `14-bugfix-case-governance.md` 在来源期次 `bugfixes/` 追加 `bugfix-case/v1`，由 Long 修复、Testing 定向验证；实际修复、测试和发布事实只进入 Case，不进入原 14/15。
- `test_defect`：仅测试数据、临时执行配置、证据或 Testing Runtime 修正为 `fix_in_test`；仓库测试代码/测试入口/CI 配置的新增或修复为 `fix_in_execution`，交 Long test-only patch，并按 Testing 规则绑定现有合同、精确测试资产 allowlist 与回归目标，禁止修改业务实现。不因纯测试/CI 实现缺口重开业务规划；需要改变业务实现或合同时重新 triage。
- `planning_gap`：`reopen_current_planning`；只回到真正拥有该事实的上游 SoT，再调用 08 传播受影响范围。
- `requirement_change`：先按 `02-planning-change-levels.md` 做范围准入，决定本期吸收、增量、下一期或替换本期范围；不得先改 13。
- `design_drift`：规划仍正确时优先 `fix_in_execution`；设计合同确实需要改变时才回到 05/09/11/13。只有用户路径或业务流程改变时才继续回到 03/01/02。
- `deferred_improvement`：不影响本期验收且经确认允许延期时，`defer_to_next_phase`；立即写入 `<requirement_pool_path>`。15 已存在时只在其下一期输入区引用 `POOL-ID`。
- 15 尚不存在时也直接写 Requirement Pool，并在 `discovery_checkpoint.relevant_requirement_pool_refs` 保留最小引用。Baseline 已冻结但 14/15 未真实派生时属于框架派生未完成，不得准备 execution-ready Handoff 或进入执行。

只有 `planning_gap`、`requirement_change` 或真正改变设计合同的 `design_drift` 可以触发 Planning Recovery 与 SoT 失效传播。

#### In-Phase Scope Expansion and Incremental Execution Gate

用户提出新增或修改时，范围准入结果只允许 `absorb_as_current_phase_scope`、`absorb_as_current_phase_delta`、`defer_to_next_phase`、`replace_current_phase_scope`。执行已开始后的独立能力默认进入下一期；必须留在本期的内容形成 Change Set，并执行：

```text
范围准入
-> 冻结基线保持不变
-> Change Set
-> 精确 SoT 回写
-> 08 输出受影响范围
-> 只重建受影响 TEST / TASK / 未填写框架占位
-> 增量 Handoff
```

未受影响文档、TASK、TEST、EXEC 和已经填写的执行、测试、验收、发布事实不得重置、覆盖、重新确认或重新执行。

需要 Planning 重入时，复用现有 `current-interaction.yaml`，将 `planning_status` 恢复为 `planning_in_progress`，写入冻结基线最小引用与 active Change Set 最小引用，并使旧 Handoff 按现有 `superseded` 语义退出当前执行入口。不得新增 Change Runtime、Scope Runtime、状态机或持久化文件。

active Change Set 生命周期复用既有 `decision-log.md` 与 `current-interaction.yaml`：

```text
candidate -> confirmed -> applied_to_planning -> handoff_prepared -> closed
```

- 新变化到达时先检查旧状态，不得直接覆盖 `active_change`。
- 旧 Change Set 可继续时，新 revision 基于当前有效规划视图与上一 revision；新变化使旧 revision 失效时，旧快照追加 `superseded`，新快照引用被替代 revision。
- `decision-log.md` 保留全部追加式 Change Set Decision Snapshot；`current-interaction.yaml` 只保存当前 revision、状态与 `decision_ref`。
- 当前 active Snapshot 必须保存相对冻结 Baseline 的累计有效增量，包含仍有效前序 revision 与当前 revision 的完整影响范围、TASK 分类和执行选择；不得只写当前局部差量。旧 revision 保留实际最后状态，active 指针前移不自动等于 `closed` 或 `superseded`。
- 同一 Change Set Decision Snapshot 必须同时包含完整 Change Set 和按 08 唯一格式生成的 Recovery Output。Recovery 通过 `planning_execution_baseline_reference + active_change.decision_ref` 精确读取该 Snapshot，恢复累计有效范围，不扫描整个历史拼装当前状态。

### 9.3 发布后基线更新与期次关闭

```text
验收结果
-> 发布判定
-> 实际发布
-> 更新 PROJECT-CURRENT-BASELINE
-> 更新当前前端体验事实
-> 本期关闭
```

- Planning 只定义 15 的更新条件，不填写真实验收、发布或基线更新结果。
- 只有实际发布确认后才更新生产当前事实；已验收未发布仍保持交付状态。
- 本期关闭后 00–15 历史只读。旧期次只允许受控修正事实错误，以及按 `14-bugfix-case-governance.md` 在 `bugfixes/` 追加不参与 baseline hash 的 Bugfix Case；独立新增需求默认进入下一期。
- Bugfix 发布不立即更新基线；必须等待原 Bug 生产复验、同类型问题验证、Case 和 Issue 关闭后，才把已部署事实与 Case 引用写入 `PROJECT-CURRENT-BASELINE.md`。
- 下一期始终从最新 `PROJECT-CURRENT-BASELINE.md` 开始，并读取 `<requirement_pool_path>` 做 `same / conflict / unrelated` 判断；需求池不得覆盖当前基线。

## 10. Planning Document Mode

按 03 的职责和 06 §15 的装配规则选择适用文档。按 10 §1–5 批量装配，在阶段结束或阻断时回写进度。§11 的项目按对应文档在内部检查一次，修订后只复核受影响项。交接准备完成按 10 §0、§7–8 收尾。

## 11. Planning Completion Gate

分三个时点检查，避免用尚未生成的下游文档阻塞业务讨论。

- 业务确认后检查 00 §8、当前基线、业务范围、验收口径、风险及交付去向。无法消解的冲突列为待决，不能默认用户接受。
- 文档定稿时按下列标题检查实际装配的流程、对象、场景、模块、状态、接口、权限、架构、外部能力、设计与测试。不涉及的专项直接跳过，不生成空表。涉及数据库时按 13 的合同与校验器检查。
- 开发交接时检查任务、命名、完整性、设计绑定、开发前依赖及 14/15 框架。planning_only 跳过实现类检查。

### Flow Completeness Gate

检查：

- 每个 P0 REQ 已映射到 FLOW。
- 每条 FLOW 有合法入口。
- 每条 FLOW 有必要前置。
- 每条 FLOW 有成功终态。
- 每条 FLOW 有异常或阻断结果。
- 每条 FLOW 有禁止跳步 / 非法路径。
- 每个高风险流程已完成场景复述与用户确认。
- 每条 FLOW 已关联后续 TEST-ID 或明确待测试映射。

不满足时：

```text
Planning Context = INCOMPLETE
```

不得进入 Planning Document Mode。

--------------------------------------------------

### Journey-Object Consistency Gate

检查：

- 每条 FLOW 的前置对象存在。
- 每一步产生或改变的对象存在。
- 每个关键动作都有合法角色资格关系。
- 每个关键终态都有业务事实支撑。
- 每个旧流程或旧对象的处理状态明确。
- 每条反向验收都有对应禁止关系。
- 不存在旧对象驱动目标新流程的隐式关系。

规则：

- 不满足时，02 不得确认。
- 涉及 01 旅程定义缺失时，01 必须回退修正。
- 在 Planning Conversation Mode 中发现缺失时，Planning Context = INCOMPLETE。

--------------------------------------------------

### Scenario Consistency Gate

检查：

- 每个 P0 FLOW 至少有一个 SCN。
- 每个 SCN 只引用既有 FLOW。
- 每个 SCN 的进入条件不弱于 FLOW 前置。
- 每个关键异常有恢复、退出或人工协助路径。
- 03 未新增主业务旅程。
- 03 未改变 FLOW 的合法入口、终态或禁止路径。

规则：

- 不满足时，03 不得确认。
- 涉及 FLOW、对象关系、资格、前置、终态或禁止路径缺失时，必须标记上游 write-back required，并回到 01 或 02 修正。

--------------------------------------------------

### Module Coverage Gate

检查：

- 每个 P0 FLOW 有主模块。
- 每个关键 SCN 有承接模块。
- 每个模块有输入事实、输出能力、非责任和隔离边界。
- 旧流程隔离模块明确保护哪些 FLOW。
- 不存在模块循环依赖或模糊复用。

规则：

- 不满足时，04 不得确认。
- 旧审批、旧入口、旧状态、旧对象不得以“视情况复用”方式存在。

--------------------------------------------------

### Frontend Experience Inheritance Gate

检查：

- 已读取 `PROJECT-CURRENT-BASELINE.md` 中当前前端体验基线及权威来源。
- `style_inheritance_decision.mode` 仅为 `inherit_current / extend_current / replace_current`。
- 用户未明确要求整体改版且现有体系可承接时，使用 `inherit_current`。
- `extend_current` 只增加现有体系缺少的组件或适配能力，没有重定义全局体系。
- `replace_current` 具备明确用户要求或不可承接证据，并列出受影响页面、提示词、组件和设计资产。
- 05、09、11、13 与 Handoff 对前端基线、允许扩展和禁止重定义的绑定一致。
- `05.style_inheritance_decision = 09.frontend implementation binding = 13.UI TASK frontend binding = Handoff.frontend_experience_binding`；绑定内容引用可追踪。execution_ready 的 revision 由 Handoff 顶层 `planning_baseline_revision`、增量时的 `active_change_revision` 和 `incremental_execution_contract` 中的 TASK contract revision 共同锁定；planning_only 不因此生成 Baseline、Change Set 或执行合同 revision，也不在 `frontend_experience_binding` 内重复定义第二套 revision。

规则：

- Gate 未通过时，05 不得确认，UI TASK 不得 Ready。
- 不得创建第二份项目级设计基线文件。
- 本 Gate 通过后再运行 UI/UX Design Readiness Gate。

--------------------------------------------------

### UI/UX Design Readiness Gate

检查：

- 每个 P0 SCN 已映射 PAGE。
- 每个 PAGE 有合法进入条件和 UI STATE。
- 每个 UI STATE 有唯一主操作。
- 已确认新的 PROMPT-STYLE，或存在已确认的 inherited frontend baseline reference。
- `style_inheritance_decision` 已确认且 mode 合法；用户未要求整体改版时默认为 `inherit_current`。
- P0 页面提示词已准备。
- 关键模块图需求已识别。
- UX 是否可由现有 UI 图覆盖已明确。
- 需要出图的项已按 UI/UX 规则 11 §13 完成资产获取和视觉确认；尚未收到或未确认的项保持明确阻断，不得伪造已确认。
- `current-interaction.yaml.document_assembly.design_asset_collection.collection_status: complete`，或本期经确认没有必需 UI/UX 图；仅保存提示词不能代替必需的真实资产和用户确认。
- 05 已包含唯一 `design_delivery_manifest`；设计事实和资产闭合时为 `design_ready`，仍缺内容或资产时为 `blocked` 且原因明确，不要求尚未生成的 11、13 或 Handoff 引用。
- 每个本期设计范围内的 PROMPT 都包含 target tool、参考资产 revision、输出规格、negative constraints 和可直接复制的完整 `prompt_body`。
- 每个本期设计范围内的 PAGE / UI-MOD 都包含 design token、布局、响应式、组件、状态、内容、无障碍、动效反馈与实现验收断言。
- 每个关键 UX-SCN 都包含 From state、Trigger、Preconditions、Pending、Success、Failure、Retry、Cancel、Back、Forbidden actions 与 Visible evidence 的状态迁移表。
- UI/UX 结构校验脚本以 `--allow-design-ready` 或 `--allow-blocked` 通过，或脚本不可用时已逐项完成并记录同等检查。

规则：

- 不满足时，05 不得标记为设计就绪。
- 涉及该页面的 UI 依赖开发任务不得生成或进入可执行状态。
- 不依赖 UI 的后续规划文档不应被无故阻塞。
- `replace_current` 时，受影响页面提示词、模块提示词、UX 提示词和设计资产均已进入重新审查；`inherit_current` 不要求机械重做全局风格提示词。
- 任一合同引用、revision、真实资产路径或状态迁移不完整时，UI TASK 必须保持 Not Ready；不得让执行层从聊天记录、未确认图片或通用经验补齐。

--------------------------------------------------

### State Integrity Gate

检查：

- 每个 P0 FLOW 都有前置业务事实、触发事件、成功事实与阻断事实。
- 每个关键状态均有唯一来源、分类、允许迁移、非法迁移与迁移守卫。
- 交互暂态、派生动作状态、持久业务状态、异常状态、旧流程边界状态、数据域状态已区分。
- 前端、路由、本地缓存、旧审批、旧入口不得成为业务状态来源。
- 旧对象与旧状态均有明确不可映射目标。

规则：

- 不满足时，06 不得确认。
- 涉及 FLOW、DOMAIN、SCN、MODULE 前置缺失时，必须标记上游 write-back required，并回到 01 或 02 修正。

--------------------------------------------------

### API Contract Gate

检查：

- 每个 P0 FLOW 至少有 QUERY、COMMAND、DECISION_VIEW 或 LEGACY_BOUNDARY 合同承接。
- 每个 COMMAND 都引用 06 的业务事件、前置事实和迁移守卫。
- 每个 COMMAND 都有幂等和并发语义。
- 每个 API 都声明访问上下文、业务资格和错误恢复方向。
- 旧审批字段、旧审批状态、旧审批接口无法进入新 COMMAND 的输入、判断或返回。
- 每个 API 都有正向与反向 TEST 映射。

规则：

- 不满足时，07 不得确认。
- 07 不得把 08 作为正式上游 SoT。

--------------------------------------------------

### Permission Decision Gate

检查：

- 每个关键 COMMAND 都有 PERM-ID。
- 每个 PERM 都明确动作、资源、允许主体、允许范围、资格、状态前置和数据域前置。
- 权限拒绝、范围拒绝、状态阻断、旧流程阻断、数据域阻断、外部能力阻断已区分。
- 工作人员协助能力没有越权。
- 历史对象只读边界已明确。
- 每个关键 PERM 均有自动化测试映射。

规则：

- 不满足时，08 不得确认。
- 前端隐藏、禁用或不展示按钮不得视为权限实现。

--------------------------------------------------

### Architecture Binding Gate

检查：

- 每条 P0 FLOW 都有逻辑架构承接位置。
- 每个关键逻辑模块已选择 `extend_existing_domain`、`reuse_shared_capability` 或 `create_stable_business_domain`，并关联稳定业务概念。
- 已优先核实现有稳定业务域；`create_stable_business_domain` 具备无法复用原因、长期职责边界和非期次命名依据。
- 每个 Canonical API Contract 都有 Architecture Binding。
- 每项旧资产都明确允许复用什么技术基础，以及禁止复用什么业务语义。
- 旧审批、旧入口、旧状态无法进入新 Command、新 State 或新 Decision View。
- 外部能力未完成 10 选型时，不得伪装为具体 Provider 已确认。
- 架构风险只移交 12，不在 09 重复定义正式 RISK。
- 09 未生成具体目录、类名、ORM/Migration 实现代码，也未把数据域隔离解释为期次物理命名空间；本期改变持久化结构时，确切物理名称与结构已在唯一数据库合同中确认。

规则：

- 不满足时，09 不得确认。
- 09 启动前必须读取并引用 PROJECT-CURRENT-BASELINE。

--------------------------------------------------

### Capability Decision Gate

检查：

- 每项外部能力都有 CAP-ID。
- 每个 CAP 都关联 FLOW、MODULE、ARCH、TEST 和 RISK。
- 每个 CAP 都明确候选方案、选型状态、选择理由、官方事实和关键前提。
- 官方事实、权限、鉴权、版本、配额、计费、目标端兼容性未确认时，必须标记阻断范围。
- 页面可打开、JSSDK ready、Mock 成功、代码存在，均不得视为真实能力成功。
- 未完成 Capability Development-Entry Evidence Gate 的 CAP，不得进入相关开发任务。
- planning 阶段不得标记 `real_environment_verified` 或 `release_ready`。

规则：

- 不满足时，10 不得确认。
- 10 已确认不等于 Provider 已接入、已真机验证或已上线。

--------------------------------------------------

### Test Design Gate

检查：

- 每条 P0 FLOW 都有正向业务流程测试。
- 每条 P0 FLOW 都有前置阻断、状态、接口、权限、旧流程和回归测试。
- 涉及外部能力的 FLOW 都有真实环境能力测试。
- 涉及页面和交互的 FLOW 都有 UI 行为或 UX 测试。
- 每条测试都明确自动化等级。
- 11 中的测试顺序与 01 FLOW 顺序一致。
- 11 不记录实际测试结果。
- 涉及前端时，已验证布局继承、同类组件和交互一致、主次操作符合 05、空/错/加载/禁用/反馈一致、多端适配遵循基线，并检查无依据全页重绘与重复组件。

规则：

- 不满足时，11 不得确认。
- 11 不得定义测试代码、命令、fixture 脚本、执行调度或实际证据内容。

--------------------------------------------------

### UI/UX Execution Readiness Gate

仅在本期存在 UI TASK、11 已确认且 13 草案已形成时运行；不作为 05 设计就绪的前置。

检查：

- 05 `design_delivery_manifest.execution_readiness` 已从 `design_ready` 提升为 `execution_ready`，且 `unresolved_design_refs: []`。
- 每个 UI TASK 引用的 Prompt、PAGE/UI-MOD、UX-SCN 与 ASSET 都携带精确 revision，并能在 05 解析。
- 所需 ASSET revision 真实存在且为 `visual_confirmed`，包含真实路径/引用、用户确认来源和确认时间。
- 05 Manifest 的 `consistency_test_refs` 与 11 中适用 UI/UX TEST 一致。
- 13 `frontend_contract_binding` 与 05 Manifest 的路径、ID、revision 和 TEST 一致。
- 使用校验脚本的 execution-ready 默认模式通过，或脚本不可用时已逐项完成并记录同等检查。

规则：

- Gate 未通过时，对应 UI TASK 不得通过 Task Contract Gate 或进入 Ready；非 UI TASK 不被无故阻塞。
- 13 确认并准备正式 Handoff 时，再将 Handoff `frontend_experience_binding` 与 05/11/13 逐项比较；不允许为了提前通过本 Gate 伪造尚未生成的 Handoff。
- 任何设计内容变化必须提升对应 revision，并按 08 精确失效旧绑定。

--------------------------------------------------

### Risk / Dependency / Open Item Gate

检查：

- 每个正式 RISK 已归并为唯一风险。
- 每个 BLOCKER 有阻断阶段、处理策略与关闭条件。
- 每个 DEP 有验证来源和最晚解除阶段。
- 每个 OPEN 有回写目标和确认主体。
- 关键 OPEN 未关闭时，相关任务不得进入 13。
- 12 不重复定义已确认业务规则、状态、接口、权限或 UI 事实。

规则：

- 不满足时，12 不得确认。
- 01–11 只能移交风险信号、风险移交项、阻断提示或待确认问题，不得创建重复正式 RISK-ID。

--------------------------------------------------

### Task Contract Gate

仅当 `requires_execution_handoff: true`、本期实际装配 13 时运行本 Gate 及其后的 Implementation Naming Gate、Implementation Contract Completeness Gate；`planning_only` 不运行这些实现类 Gate。

检查：

- 每条 P0 FLOW 至少有一个主 TASK。
- 每个 TASK 可追溯到 FLOW / STATE / API / PERM / ARCH / TEST。
- 关键 OPEN 已关闭。
- 每个 CAP 任务只引用已确认的选型与门禁。
- 每个旧流程隔离要求均被至少一个 TASK 承接。
- 每个 TASK 有 Ready Gate、完成合同和回写目标。
- TASK 不引用不存在、未装配或未确认的 FLOW / STATE / API / PERM / ARCH / CAP / TEST 结论。
- 每个 TASK 具有合法 `task_revision`；增量 TASK 与前一合同的关系和执行处置明确。
- 同一 TASK ID 发生合同修订时，`previous_contract_revision` 必须精确指向上一合同 revision，`previous_task_id` 指向自身；跨 TASK 的 `extends / replaces / supersedes` 同时指向前一 TASK 与其合同 revision。
- UI TASK 已通过 UI/UX Execution Readiness Gate，并绑定 05 真实路径、Manifest、Prompt/PAGE/UI-MOD/UX-SCN/ASSET revision、TEST、当前前端体验基线、允许扩展和禁止重定义内容。
- 持久化 TASK 已绑定 09 当前数据库合同及 `physical_data_design`；复用未变结构有真实 Schema 来源，新增/修改范围只包含合同列出的存储单元和结构，且明确禁止合同外造表或补字段。
- active Change Set 存在时，未受影响 TASK 按实际状态继续分类：未开始且仍需执行者为 carried-forward pending 并保持 `execute`，正在执行者保持 `resume`，已完成者为 `completed_locked`；只有纯背景项为 `context_only`。

规则：

- 不满足时，13 不得确认。
- Task Contract Gate 只校验 13 自身及其上游 01–12；14、15 的预先存在不得作为 13 确认前置。
- 候选文件路径不等于已确认实现事实。
- TASK 不得使用“按实现时决定”“可选 A / B / C”“视情况复用”“后续再看”。

--------------------------------------------------

### Implementation Naming Gate

检查：

- 所有 TASK 的 Planning ID 仅用于 `trace_only`。
- 不存在期次、Sprint、阶段、版本或 Planning ID 被当作候选实现名称。
- 每个 P0 TASK 已关联稳定业务概念、实现承接策略和优先核实的现有业务域。
- `create_stable_business_domain` 具备 09 的架构依据。
- 数据域隔离没有被解释为期次物理命名空间。
- 候选实现位置优先指向已有稳定业务域。
- 不存在诱导执行方创建任何带期次、阶段、Sprint、迭代或版本命名空间的代码、模块、API、权限或数据资产。

规则：

- Gate 未通过时，13 不得确认，不得派生 14/15，不得准备正式 Handoff。
- 必须回到 09 或 13 修正；不得把命名决策推迟为执行层静默处理。

--------------------------------------------------

### Implementation Contract Completeness Gate

按任务实际内容检查；详细参数状态与事实归属以 `04-planning-format-spec.md#implementation-contract-parameter-status` 为唯一来源：

- 会改变业务合同、用户体验、API、数据、状态、权限、测试、验收或发布判断的参数已确认，或明确为 `blocking_open`。
- 文件/图片任务适用时，类型、大小、数量、必传、失败阻断、重试/恢复、替换/删除和对象绑定边界已闭合。
- 时间、输入、查询和外部能力参数只检查实际涉及项，不为格式完整追问无关值。
- 纯技术参数可以 `explicitly_delegated`，但已写明决策范围、既有规范、允许边界、验证方式和不可影响的业务结果。
- 不存在只写“实现时决定”的委托。
- P0 TASK 不存在未关闭的 `blocking_open`。
- 不存在会让开发执行到一半才必须向用户追问的 P0 业务参数。

规则：

- Gate 未通过时，13 不得确认；缺失参数回写真正拥有该事实的上游 SoT，并由 12 保留对应 OPEN。
- P0 主流程存在 `blocking_open` 时，不得派生 14/15，也不得准备正式 Handoff。
- 不得用 AI 猜测或行业默认值绕过确认。

--------------------------------------------------

### Execution Prerequisite Readiness Gate

仅当 `requires_execution_handoff: true` 时运行。配置需求正文仍由 09/10 拥有，12 拥有唯一 DEP 定义和 Planning 截止状态快照；13 与 Handoff 只保存引用和聚合结果。进入下游后，`before_cloud_test` 的实际核验状态由 Testing Runtime 的正式结果项承载，`before_release` 的实际核验状态由项目发布/安全流程承载，二者都必须引用同一 DEP-ID，禁止反向覆盖 12。

检查：

- 09/10 中每个会影响开发、启动、最小业务验证、云端测试或发布的环境、账号、权限、数据库资料、外部工具、网络、回调和秘密管理前提都已分类。
- 能由 Long 按已确认 TASK 创建的本地容器、配置模板、测试替身或脚手架已归入 TASK，不要求用户提前配置。
- 必须由用户或外部方完成的项均已在 12 形成唯一配置类 DEP，包含目标环境、责任人、最早需要阶段、脱敏验证方式、当前状态和阻断范围。
- 所有当前有效的 `earliest_required_stage: before_long` DEP 均为 `ready_verified | user_confirmed_ready | not_applicable`，且证据不包含秘密值；历史 `superseded` DEP 已解析到替代项或明确退役，不进入聚合。
- `before_cloud_test | before_release` DEP 真实保留在 12，并会通过 Handoff 精确引用；Handoff 中的引用保留 Planning 快照语义，不冒充下游实际状态，也不错误阻断本地 Long。
- 第二阶段配置反馈已按 `10` 的反馈事务落盘并回读；不存在仅在聊天记忆中宣称就绪的配置。
- 13 的 Long 前聚合结果与 12 一致，没有复制配置步骤、秘密值或第二份依赖正文。

规则：

- Gate 未通过时，12 可以确认当前依赖事实，但 13 不得确认执行就绪，不得派生最终 execution-ready 基线或准备正式 Handoff。
- Planning 可以继续引导用户补齐一个或一批互不依赖的安全配置动作；不得把未就绪依赖转移给 Long 后仍宣称 `execution_ready`。
- 禁止读取、输出或持久化 Token、密码、私钥、Cookie、完整连接串、内网地址、生产账号和生产数据。存在性检查或用户在批准渠道完成后的明确确认足以形成对应脱敏证据。

--------------------------------------------------

### Execution and Acceptance Framework Derivation Gate

仅当 `requires_execution_handoff: true` 且 13 已确认、14/15 已派生时运行；`planning_only` 不运行本 Gate。

检查：

- 13 状态已确认。
- Planning Execution Baseline 已冻结并被 14、15 与 Handoff 引用。
- 14 已按 TASK 预置 `EXEC-<TASK-ID>` 空白执行项。
- 14 已继承 TASK 的目标、完成合同、预期 TEST、RISK / DEP / CAP 阻断与偏差回写位置。
- 14 只包含框架和待填写位置。
- 每条 P0 FLOW 都有预置验收项、风险关闭条件和发布影响。
- 15 已包含 TEST-ID、CAP 真实环境要求、RISK 关闭条件、DEP 解除条件、发布门禁和基线更新条件。
- 14、15 只使用已确认 01–13 的引用。
- 14、15 没有任何实际执行、测试、真实环境、验收、发布或基线更新事实。
- 14、15 的框架生成状态、框架完整性和实际事实状态符合统一状态模型：`generated` / `complete` / `not_required` / `not_started`。
- `assembled_documents` 只包含已经真实生成的路径。
- Handoff 尚未生成，或会在本 Gate 通过后基于实际路径重新生成。
- 所有 EXEC、TEST、CAP、发布与基线事实初始只能是 `not_started` 或空白待填。
- 14 未填写实际代码改动、实际文件修改、自动化测试通过、接口已联调、真实外部能力可用、真机验证完成、最终验收通过、可发布或已发布。
- 15 未填写通过、失败、已验收、真实环境已通过、可发布、已发布、生产已更新或 PROJECT-CURRENT-BASELINE 已更新。
- 增量派生时只追加或重建 Change Set 涉及且尚未填写事实的占位；已有真实事实和未受影响 EXEC / TEST / 验收项保持原样。
- 增量 Handoff Completeness Gate 已通过，原基线未完成且仍有效的 TASK 无遗漏、无重复分类。

规则：

- 14、15 不得反向定义业务、状态、接口、权限或测试标准。
- 14、15 不需要独立用户确认作为 Planning 完成前提。
- Gate 通过后的唯一允许动作是：生成实际 `assembled_documents`，基于真实路径生成唯一正式 Handoff Package 并标记为 `prepared`，然后按 10 §0 处理可选 PRD 审阅。只有已跳过审阅或整体确认后，才允许标记 Planning Handoff Complete。

--------------------------------------------------

## 12. 关键决策与交接完成

只在需要跨中断追溯授权、关键取舍或冻结后变更时，向本期 planning-runtime/decision-log.md 追加 Decision Snapshot。普通问答、校验通过和装配进度不记流水账。只写结果、依据和影响，不记录原始对话或内部推理。ID 使用 DEC-<TYPE>-<SEQ>，本期内唯一。

Decision Snapshot 格式：

```yaml
timestamp:
decision_id:
stage:
status:
current_understanding:
decision:
reason:
risk:
source:
impact:
supersedes:
next_action:
```

`decision_ref` 的唯一语法为：

```text
<phase_planning_runtime_directory>/decision-log.md#decision_id=<DEC-ID>
```

它必须同时命中真实文件与其中唯一 `decision_id`，不得只写文件路径、自然语言标题、时间戳或不稳定 Markdown 标题。Change Set Snapshot 在上述通用外壳内同时保存完整 `change_set` 和 08 的 `recovery_output`；两者共享同一 `decision_id`，不得拆成两个不可关联的日志条目。

Decision Status：

```text
candidate
confirmed
superseded
rejected
```

规则：

- 用户尚未完成场景级确认前，关键业务流只能记录为 `candidate`。
- 只有用户明确确认后，才能记录为 `confirmed`。
- 后续被用户纠正时，追加新 Snapshot，并把旧决策标记为 `superseded`。
- 明确讨论但不采用的方案记录为 `rejected`。
- 不得静默覆盖已有关键决策。

### PLANNING_COMPLETE

共同条件：

- 影响范围的业务决定均已应用并持久化，`discovery_checkpoint.status: compiled_into_planning_context`，不存在只留在聊天或压缩摘要中的有效业务事实。
- 本期所有确认延期项均已写入 Requirement Pool；所有确认纳入当前期的 `same` 池条目均已删除，已解决的 `conflict` 条目已先更新为用户最新需求。
- 本期实际装配文档已生成并确认。
- `assembled_documents` 与 `handoff_role_mapping` 已基于真实路径生成。
- Handoff Branch Consistency Check 已通过；Planning Context、本期 `current-interaction.yaml` 恢复镜像、Document Assembly Plan 与 Handoff 的分支字段一致，前三者的 `decision_status` 均为 `confirmed`。
- 按 10 §0 完成委托范围与实际交接的最终核对并留存依据，或按 10 §7 完成人工最终确认。
- `current-interaction.yaml` 的待处理反馈已清空，`planning_status` 已设为 `planning_handoff_complete`。

`execution_ready` 附加条件：

- 13 已确认，14/15 已派生且 Execution and Acceptance Framework Derivation Gate 已通过。
- Task Contract Gate、Implementation Naming Gate 与 Implementation Contract Completeness Gate 已通过。
- Execution Prerequisite Readiness Gate 已通过。

完成时按 10 §8 更新当前检查点。PLANNING_COMPLETE 是交接完成标记，不另建事件文件。
