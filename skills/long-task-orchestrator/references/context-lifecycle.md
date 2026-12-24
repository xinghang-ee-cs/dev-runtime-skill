# 上下文生命周期

## Runtime State Ownership

```text
skills/long-task-orchestrator/references/ -> Runtime Kernel / Runtime Procedure / Runtime State Template
Phase Runtime Directory -> Runtime State / Runtime Log / Runtime Recovery Data
```

Phase Runtime Directory 是当前期次 Runtime 目录，示例：

```text
<phase_runtime_directory>/
```

Phase Runtime Directory 属于项目资产，属于当前期次资产，默认长期保留，直到项目交付。

```text
Phase Runtime Directory != Temporary Workspace
Phase Runtime Directory != Skill Cache
Phase Runtime Directory != Cleanup Target
```

恢复时必须从当前 Phase Runtime Directory 恢复。

禁止：

```text
recover_project_state_from_skill_references
store_project_execution_record_in_skill_references
store_project_validation_record_in_skill_references
store_project_decision_record_in_skill_references
delete_phase_runtime_directory_during_cleanup
```

`long-workflow-state.json` 只保存跨阶段前向账本，不复制 TASK 状态、Matrix 或证据。初始 cycle 为 `preflight -> execution -> completion_validation -> ready_for_local_test`；patch 通常从 ready 以递增 cycle 开始 `patch_execution -> patch_validation -> ready_for_local_retest`。若进入 `completion_validation | patch_validation` 后发现必须改 source、合同或证据，也必须从当前验证阶段开启递增 patch cycle，不倒退或改写旧 cycle。只允许脚本原子追加 hash-chained transition；禁止手改、跳级、覆盖历史或把 blocker 表达为回退。同一阶段内部继续按 `task.md` 依赖关系串行或并行，不把单项命令拆成 workflow stage。

## 失效条件

```text
formal_plan_changed -> INVALIDATE
api_contract_changed -> INVALIDATE
data_model_changed -> INVALIDATE
permission_rule_changed -> INVALIDATE
state_flow_changed -> INVALIDATE
runtime_recovery_failed -> INVALIDATE
agent_boundary_conflict -> INVALIDATE
formal_plan_changed_after_upstream_writeback -> INVALIDATE
task_source_changed -> INVALIDATE
base_dependency_changed -> INVALIDATE
planning_handoff_changed -> INVALIDATE
planning_baseline_revision_changed -> PRECISE_INVALIDATE
active_change_revision_changed -> PRECISE_INVALIDATE
incremental_execution_contract_changed -> PRECISE_INVALIDATE
execution_constraints_changed -> INVALIDATE
frontend_experience_binding_or_design_revision_changed -> PRECISE_INVALIDATE
```

失效后先区分全局恢复失败与合法增量 Handoff。合法增量 Handoff 必须精确传播：

```text
STOP
-> 设置 invalidated_by
-> 升级 context_version
-> 读取新 Handoff 的 revision 与六类执行队列
-> 只将 reexecute_affected_part 和确实被替代/取消的运行片段设为 INVALIDATED
-> 保持 execute_only 中 carried-forward pending TASK 的 TODO 与原合同
-> 保持 resume_only 中未受影响的可靠检查点
-> 保持 completed_locked 的 DONE、EXEC 与验证证据
-> 保持 context_only 不可执行
-> 保持 cancelled 历史且禁止执行
-> 重新加载当前有效 Planning Handoff 与 Source of Truth
-> 重新生成 Runtime Context
-> 只生成或修订允许队列中的受影响 task
```

`runtime_recovery_failed`、无法解析 revision 或队列冲突仍按保守全停处理；但不得因为存在新的 Change Set 就无条件失效整个期次。

## 首次 Runtime Bootstrap 与已有 Runtime 恢复

首次 Runtime Bootstrap 尚未创建 Baseline 时，不进入恢复判定：

```text
first_runtime_bootstrap
+ Planning Handoff Intake passed
+ Phase Runtime Directory not yet created
+ Baseline not yet created
-> create Runtime Directory and Runtime State
-> inspect environment
-> create current phase Baseline
-> mark project_execution_baseline_status = current
-> continue remaining Preflight Gates
```

首次 Bootstrap 中的 Baseline 缺失不是 `runtime_recovery_failed`。

只有恢复已有 Runtime 时才应用 Baseline 恢复阻断：

```text
existing_runtime_recovery
+ project_execution_baseline_file missing
or project_execution_baseline_status in stale|missing|invalidated
-> execution cannot resume
-> STOP
-> refresh_environment_baseline
-> update current phase Baseline
-> rerun Runtime Recovery Consistency Gate
```

## 恢复

阶段切换、暂停或输入变化时在 `current-runtime-context.md` 更新当前阶段、有效任务、版本、阻塞与下一步引用。任务结果和验证证据留在各自文件，不定时抄录进度。恢复时对账 Planning、队列、工作流、任务表、基线与有效证据，只重做受影响部分。全局身份或版本冲突先停止。旧检查点仅作恢复线索，保留原始记录，不改已密封目录。
