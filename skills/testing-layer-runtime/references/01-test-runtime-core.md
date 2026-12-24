# 业务验收与恢复

Testing 只写本期测试目录，不回写 Planning SoT。本地业务/E2E 与部署后云端业务/E2E 分别取证，不能互相替代。

## Test Intake Gate

在 Test Planning Phase 前，AI 必须在 Runtime 内部确认：

```text
current_test_epoch:
writeback_target:
planning_baseline_revision:
active_change_revision:
current_deployment_revision:
long_testing_handoff:
required_validation_gate:
planning_test_scope:
execution_prerequisite_readiness:
business_journey_scope:
frontend_experience_binding:
frontend_contract_validation_summary:
manual_required:
server_required:
release_required:
destructive_boundary:
evidence_requirements:
```

以上清单不得作为表单要求用户填写。缺少关键信息时，通过自然语言一次只追问一个当前阻塞事实。

对账 `runtime_epoch`、Planning/Change revision、TASK revision、Matrix revision、有效验证 ID 和就绪凭证。不得接受仅作上下文、锁定或取消的 TASK 进入执行范围。涉及 UI 时核对 05、Handoff、Long 摘要的页面、交互与资产版本，无未解决偏差才能继承。版本不明或范围冲突先暂停。

## Business Journey Test Matrix And Coverage Gate

`<phase_testing_runtime_directory>/test-plan.md` 是本期业务旅程覆盖关系的唯一 Testing 实例。它从 Planning Test and Acceptance Plan 读取 FLOW/TEST 范围，从 Long Handoff 与 `test-results.md` 读取证据引用；不重新定义业务规则，也不保存测试项正式状态。

它与 Long 的 `required_validation_matrix` 职责不同：Long Matrix 定义并门禁开发期自动化验证；本矩阵只按 FLOW 汇总 Long 结果与 Testing 后续人工、真机和部署后云端证据，不复制 Long 的命令、后置条件或正式结果状态。

唯一字段格式见 `05-test-writeback.md#test-planmd-格式`；本文件只定义覆盖与完成规则，不复制 schema。

规则：

- 每个适用 P0/P1 FLOW 必须唯一映射，不得因已有大量单元、组件、接口或页面测试而省略完整旅程。
- `local_business_e2e.result_refs` 和 `deployed_environment_e2e.result_refs` 只能引用 `test-results.md` 的正式结果或其已索引 Long evidence；矩阵不得另写 `passed/failed` 形成第二个状态源。
- 成功旅程必须从已确认合法入口开始，经过关键业务动作，到达可观察终态。反向覆盖只包含 Planning 已定义且实际适用的非法跳步、权限拒绝、错误输入、依赖失败、重试/恢复、幂等或旧流程隔离分支。
- 单元测试、组件测试、接口片段、构建/类型检查、截图和服务器 smoke 只能作为辅助证据，不能独立关闭 FLOW 的业务/E2E requirement。
- 本期包含云端部署时，每个 P0 FLOW 的正向旅程都要求云端 E2E；P1 仅在部署差异可能改变结果或受当前变更影响时要求，例如反向代理、域名/CORS、秘密注入、云数据库/对象存储、跨服务网络、真实回调、云端权限或外部能力。其余 P1 或本期无部署目标时明确 `not_applicable` 和原因，不得机械重跑。
- Matrix revision、Planning/Long revision 或受影响合同变化时，只失效真实命中的 journey/result refs，未受影响证据保持有效。部署身份变化是例外，必须完整执行 `05-test-writeback.md#deployment-revision-reconciliation-gate`；本文件不复制切换顺序。
- 部署身份比较必须覆盖目标环境、组件/部署 revision 与脱敏 `runtime_configuration_identity`；同一代码或镜像在公开配置、路由/代理、域名/CORS、基础设施绑定或秘密版本绑定变化后属于新部署身份，旧 cloud-required 证据不得沿用。

Business Journey Coverage Gate 只有同时满足以下条件才通过：

```text
every in-scope P0/P1 FLOW mapped exactly once
+ every required local business/E2E journey has valid evidence
+ when deployment is in scope, every P0 success journey and every deployment-sensitive or change-affected P1 journey has evidence for the exact deployed revision
+ all contract-defined required negative branches have valid evidence
+ no required coverage gap is failed, blocked, missing, evidence_insufficient, or backed by stale/invalid/revision-mismatched evidence
+ no unresolved finding affects a required journey
```

本 Gate 未通过时，Testing 最终结果不得为通过，也不得进入 release-ready handoff。

Business Journey Coverage Gate 与 `07-system-risk-testing.md` 的 System Risk Coverage Gate 必须同时通过。后者复用同一矩阵、正式结果、证据索引、Change Triage 和粗粒度状态机，不建立第二份测试状态或要求整期重测。

## Environment Prerequisite Result Lifecycle

Planning Handoff 中的 `before_cloud_test_dependency_refs` 与 `before_release_dependency_refs` 只是 DEP 引用和 Planning 截止快照，不代表 Testing 时已经就绪。Testing 必须按 `05-test-writeback.md#test-resultsmd-格式` 为每个 DEP 创建唯一 `item_type: environment_prerequisite` 结果项：

- 初始为 `pending`；开始安全核验前写 `in_progress` 检查点。
- 工具通过不显示秘密值的探针核验时为 `verified`；工具不能安全读取但用户明确说明已在批准渠道完成时为 `verified_by_user_report`。
- 探针已实际执行但前提不满足时写 `failed`；无法开始写 `blocked`；已有信息不足以判断写 `evidence_insufficient`。不得把 Planning 的 `ready_verified` 等 DEP 状态值复制成 Testing `status`。
- 未就绪时只阻断 `blocking_scope` 命中的 FLOW/环境；其他本地结果和无关云端旅程继续有效。
- 需要用户操作时，一次只引导当前一个安全动作，说明业务用途、已核实的配置入口或责任主体、最短步骤、脱敏验证方式和完成后解锁范围；不得要求用户在聊天中发送秘密值、连接串、内网入口或生产数据。
- `before_release` 项可以在 Testing 中提前取得证据，但发布后的实际状态由 Release Handoff 指定的项目发布/安全流程拥有；Testing 不输出 release pass。

## Execution/Test Change Triage Gate

测试执行、人工反馈或证据核对出现偏差时，必须先形成 `change_decision`，再决定归属：

```yaml
change_decision:
  source_stage: testing
  finding_type:
  observed_result:
  expected_source:
  is_current_plan_still_valid:
  affected_ids: []
  planning_reentry_required:
  reentry_documents: []
  change_level:
  disposition:
```

| finding_type | 判定 | disposition |
| --- | --- | --- |
| `implementation_defect` | 当前 Planning 合同仍有效，实现结果偏离合同 | `fix_in_execution` |
| `test_defect` | 仅测试数据、临时执行配置、证据映射或 Testing Runtime 错误 | `fix_in_test` |
| `test_defect` | 必须新增/修复仓库测试代码、测试入口或 CI 配置；现有业务合同仍有效 | `fix_in_execution`，Long test-only patch |
| `planning_gap` | 当前 Planning 缺少执行或验收所需合同 | `reopen_current_planning` |
| `requirement_change` | 用户接受的新需求、范围或验收变化 | `reopen_current_planning` |
| `design_drift` | 需要改变架构、API、数据、权限、状态、UI/体验或验收合同 | `reopen_current_planning` |
| `deferred_improvement` | 不改变本期当前有效合同的后续改善 | `defer_to_next_phase` 或 `reject_change` |

处理规则：

- `fix_in_execution`：写入 `<phase_testing_runtime_directory>/test-issues.md` 并形成 defect handoff，交由 long-task-orchestrator patch；Testing 不改业务代码。
- `fix_in_test`：只在 Testing 获准的测试资产和 Runtime 范围修正，按 attempt 与证据规则重测。
- `test_defect -> fix_in_execution` 的唯一准入：现有需求/验收合同有效，`affected_scope` 列出精确测试代码/测试入口/CI 配置 allowlist；handoff 附缺失断言、失败复现或覆盖缺口、合同来源、回归目标与当前 revision，明确禁止修改业务实现/数据/权限/状态/API。Long 按既有 patch TASK 和验证门禁承接，不把测试覆盖缺口伪装成业务 Bug，也不为此重开 Planning 或建立新一期。若修复必须改变业务实现，先重新 triage 为 `implementation_defect`；合同本身缺失则定向回 Planning，不能沿用 test-only allowlist 扩大范围。
- `reopen_current_planning`：停止受影响测试，将 triage 证据交给 planning-layer-runtime；等待新的增量 Planning Handoff、Long 实现和 Long Testing Handoff。
- `defer_to_next_phase` / `reject_change`：记录确认依据和对当前验收的影响，不得静默忽略。
- 只失效 `affected_ids` 及依赖传播真实命中的测试；未受影响的测试、已完成证据和 Long 自动化继承结果保持有效，除非 revision 或依赖事实证明它们也受影响。
- `fix_in_execution` 恢复前必须读取 patch 后新的 Long Handoff，核对受影响 TASK revision、`required_validation_gate: passed` 和有效 evidence；随后更新业务旅程矩阵。需要云端证据的 FLOW 必须等待同一修复 revision 重新部署后复验。
- finding 只有在原观察结果不再复现、所有受影响断言已有新证据、依赖重新计算且业务旅程覆盖门禁重新通过后才能关闭；仅“代码已改”“Long 已完成”或“云端已重新部署”都不等于闭环。

## Manual Operation De-duplication Gate

按场景安排人工验证前，先合并等价操作。

每个候选人工测试必须拆解为：

- `actor`：谁操作。
- `entry`：从哪个页面、入口或设备进入。
- `precondition`：执行前必须已经成立的状态。
- `operation`：用户实际要做的动作。
- `data_domain`：测试数据、正式数据、服务器数据或真实设备数据。
- `business_assertions`：该动作需要证明的业务断言。
- `evidence_need`：需要的截图、自然语言反馈、页面状态、接口状态或其他证据。

Testing Runtime 必须生成内部 `operation_signature`：

```text
actor + entry + precondition + operation + data_domain
```

规则：

- 相同 `operation_signature` 的人工测试不得生成多个独立用户操作。
- 一个 `operation_signature` 可以覆盖多个 `case_id` 和多个 `business_assertions`。
- 已验证过的 `operation_signature` 不得再次要求用户重复执行。
- 后续 case 若只缺少新的业务断言，只能复用已有证据并追问缺失观察点。
- 权限语义、错误语义、状态语义、图片边界和复用能力类 case，必须优先复用既有权限、申请、执行、图片、历史或配置证据。
- 若已有证据无法支撑新增断言，才允许创建补充人工测试；补充测试必须只验证缺失观察点，不得重复完整流程。

## 推进和恢复

仅消费依赖已通过、证据仍有效、环境和授权匹配的候选项。先做自动验证，再由用户补充无法代办的部分。操作前后均核对 [风险边界](04-destructive-boundaries.md)。共享账号、资源或有顺序依赖时串行。全局身份、写入、版本或安全边界不可靠时停止，单项问题只阻断依赖它的路径。

### 测试开始前检查点

[结果格式](05-test-writeback.md#test-resultsmd-格式) 唯一枚举正式类型。为每个项保留 `item_id`、`item_type`、`attempt`、`environment`、`environment_revision_ref: not_applicable`（云端改用部署引用）、预期证据和依赖。实际执行前记 `in_progress`、开始时间与依赖核对结果。独立自动化同一批可一次写入；已完成的 Long 证据可直接批量登记继承结果，无需模拟开始事件。人工操作按场景保存，涉及不可逆或有外部影响的操作须先获得明确授权并单独保存检查点。

### 测试完成后检查点

结果、证据和未满足的观察点写入同一份结果文件，核对后才推进依赖项。失败、中断、部署切换与危险动作立即落盘。仅实际重试时递增 attempt，保留旧证据和原因。恢复时先对账阶段账本、合同、环境与未完成项；无可靠结论标记 `interrupted_pending_reconcile`，先核对已发生的副作用，禁止盲目重放。写入失败立即停止。

## 状态枚举

所有测试项（`case_id`、`MANUAL-OP`、真实设备验证项、部署后业务/E2E 验证项、服务器验证项、环境前置核验项）共享以下状态枚举：

| 状态 | 含义 | 使用约束 |
| --- | --- | --- |
| `pending` | 已规划但尚未开始；属于 test-results.md 的测试项生命周期初始状态 | — |
| `in_progress` | 已开始执行，尚未产生最终结果 | 必须写入检查点，不得只在对话中声明 |
| `reused_from_long` | 继承 long 自动化结果 | 需附带 evidence source 和 writeback_status |
| `verified` | 已验证通过 | 需附带证据引用 |
| `verified_by_user_report` | 由用户自然语言反馈确认通过 | 需附带用户反馈证据 |
| `failed` | 验证执行后结果不通过 | 需附带 `blocker_or_failure_reason` |
| `blocked` | 被阻塞（非依赖原因） | 需附带 `blocker_or_failure_reason` |
| `blocked_by_dependency` | 被前置依赖阻塞 | 需记录具体阻塞的依赖项 |
| `evidence_insufficient` | 证据不足，无法判定 | 需记录 evidence_missing_reason |
| `interrupted_pending_reconcile` | 曾开始但中断，需恢复确认 | 不得假设通过或失败 |
| `deferred` | 延期处理 | 需记录延期原因 |
| `deferred_to_p2` | 延期至 P2 | 需记录 P1/P2 变更原因 |

状态使用约束：

- `in_progress` 必须被定义为正式状态，不得只存在于自然语言描述。
- `interrupted_pending_reconcile` 必须专门表示"曾开始但没有可靠完成结果"的状态。
- `failed` 与 `blocked` 的区别：`failed` 表示验证执行后结果为不通过；`blocked` 表示无法开始验证。
- 不允许用 `pending_manual`、`pending_server` 等队列状态替代当前测试项的实际执行状态。
- 队列状态、环境分类、最终结果状态应保持语义分离，避免混用。

## MANUAL-OP 覆盖 Case 规则

同一场景可以合并展示与一次落盘。每个断言分别判断，通过 `covers`、`covered_by` 和证据 ID 关联。已确认部分不再询问，缺证据的断言保留 `evidence_insufficient`，不可整批标记成功。
