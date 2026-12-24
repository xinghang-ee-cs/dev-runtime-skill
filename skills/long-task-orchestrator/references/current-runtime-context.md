# 当前 Runtime 上下文模板

本文件是 Runtime State Template。

实例化位置：

```text
<phase_runtime_directory>/current-runtime-context.md
```

禁止在本文件保存某一期项目运行状态。

## Template

```yaml
runtime_epoch: <project-phase-runtime-epoch>
context_version: 1
phase_runtime_directory: <phase_runtime_directory>
project_root_ref: <从 phase_runtime_directory 到项目根目录的相对路径>
runtime_mode: main
based_on_plan: <confirmed Development Landing Checklist path>
recovery_source: <confirmed Development Landing Checklist path>
planning_handoff_source: <current valid Planning Handoff path>
planning_baseline_revision: <Planning Execution Baseline revision>
active_change_revision: <incremental Handoff revision; omit this key for initial Handoff>
incremental_execution_contract_snapshot:
  execute_only: []
  resume_only: []
  reexecute_affected_part: []
  context_only: []
  completed_locked: []
  cancelled: []
  prohibited_actions: []
execution_constraints_source: <field/path reference in Planning Handoff>
execution_constraints_status: <passed | failed | invalidated>
execution_prerequisite_readiness_source: <Planning Handoff path>#execution_prerequisite_readiness
execution_prerequisite_readiness_status: <passed | blocked | invalidated>
frontend_experience_binding_source: <Planning Handoff path>#frontend_experience_binding
frontend_contract_intake_status: <passed | blocked | not_applicable | invalidated>
frontend_execution_snapshot:
  design_document_path: <UI 不适用时省略整个 snapshot>
  design_contract_version: ui-ux-execution/v1
  design_manifest_ref:
  prompt_refs: []
  page_contract_refs: []
  module_contract_refs: []
  interaction_contract_refs: []
  confirmed_asset_refs: []
  consistency_test_refs: []
implementation_contract_status: <passed | blocked | pending>
dependency_governance_status: <passed | blocked | not_applicable | pending>
capability_governance_source: <confirmed Capability Governance path or null>
current_effective_phase: preflight.pending
current_effective_status: phase_runtime_directory_created
active_patch_id: null
patch_source: null
last_patch_event: null
last_validation_id: null
ready_for_local_test_since: null
ready_for_local_retest_since: null
open_blockers: []
open_manual_required: []
invalidated_by: null
recovery_required: false
task_file: <phase_runtime_directory>/task.md
project_execution_baseline_file: null
project_execution_baseline_status: missing
validation_results_file: <phase_runtime_directory>/validation-results.md
testing_handoff_file: <phase_runtime_directory>/testing-handoff.md
formal_execution_record: <planning handoff Execution and Integration Record path>
formal_acceptance_record: <planning handoff Acceptance and Retrospective Record path>
acceptance_status: not_started
acceptance_owner_runtime: testing-layer-runtime
active_task: null
active_big_unit: null
active_execution_unit: null
last_completed_task: null
last_updated: <ISO-8601 timestamp>
```

## Effective State Rule

字段语义：

```text
runtime_mode: main | patch
current_effective_phase: 当前唯一有效阶段
current_effective_status: 当前唯一有效状态
active_patch_id: 当前 patch id，没有则 null
patch_source: testing feedback / user confirmation / defect id，没有则 null
last_patch_event: 最近 patch event，没有则 null
last_validation_id: 最近有效验证 id
ready_for_local_test_since: 首次进入 ready_for_local_test 的时间
ready_for_local_retest_since: 最近一次进入 ready_for_local_retest 的时间
open_blockers: 当前仍有效阻塞项
open_manual_required: 交给 testing-layer-runtime 的人工/真实环境验证项
planning_baseline_revision: 当前实际消费的 Planning Execution Baseline revision
active_change_revision: 仅增量 Handoff 存在；初始 Handoff 必须省略字段而非写空值
incremental_execution_contract_snapshot: 当前 Handoff 六类 TASK 队列和 prohibited_actions 的恢复快照
frontend_execution_snapshot: 当前 Handoff 允许消费的 UI/UX 合同和资产 revision 指针；不复制 Prompt、合同正文或图片内容
execution_prerequisite_readiness_source: 当前 Planning Handoff 的前置就绪聚合字段指针；不复制配置步骤、秘密或 DEP 正文
execution_prerequisite_readiness_status: 当前 Handoff Intake 对 `before_long_status` 和 `unresolved_before_long` 的校验结果
formal_acceptance_record: 只读路径指针，不授权 Long 创建或写入正式验收记录
acceptance_status: Long 中固定为 not_started
acceptance_owner_runtime: 固定为 testing-layer-runtime
```

规则：

```text
current_effective_phase must agree with the current workflow stage
current-runtime-context.md must agree with Planning Handoff revisions and execution queue snapshot
current-runtime-context.md must match Planning for execution prerequisite readiness source and status
dependency_governance_status must agree with Preflight Result, baseline, and active task
execution_prerequisite_readiness_status must be passed before task runtime generation and must agree with the current Planning Handoff
project_execution_baseline_file remains null during first bootstrap until the Baseline instance is written and marked current
once written, project_execution_baseline_file must point to current Phase Runtime Directory
patch segment must update current_effective_status
main runtime closed does not override active patch effective status
```

## Preflight Result Template

```text
skill_loaded = false
runtime_kernel_loaded = false
source_of_truth_confirmed = <path or false>
capability_governance_confirmed = <path or not_applicable>
planning_capability_gate_passed_or_not_applicable = false
planned_capability_targets_confirmed_or_not_applicable = false
planning_handoff_intake_passed = false
planning_handoff_revision_consistency_passed = false
incremental_execution_contract_loaded = false
execution_constraints_loaded = false
execution_prerequisite_readiness_passed = false
frontend_contract_intake_passed_or_not_applicable = false
phase_runtime_directory_created = false
runtime_state_instantiated = false
implementation_contract_complete_for_task = false
implementation_placement_confirmed_for_task = false
dependency_governance_passed_or_not_applicable = false
required_validation_matrix_complete = false
preflight_passed = false
task_runtime_generated = false
runtime_context_valid = false
lifecycle_order_valid = false
execution_gate_open = false
```
