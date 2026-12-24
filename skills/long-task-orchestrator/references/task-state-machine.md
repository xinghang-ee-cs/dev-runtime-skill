# Task 状态机

## 目录

- 1–3. 状态枚举、流转与进入条件
- 4. task.md 结构与 Current Task State Table
- 5. 状态更新规则
- 6. 状态证据写入位置

本文件定义 `task.md` 的运行态状态机。

`task.md` 是运行期执行控制表，不是正式计划来源。
正式计划仍以源落地清单和计划文档为准。

## 1. 状态枚举

| 状态 | 含义 |
| --- | --- |
| TODO | 尚未开始 |
| IN_PROGRESS | 正在执行 |
| WAITING_VALIDATION | 实现完成，等待验证 |
| IN_REVIEW | 验证完成，等待主 Agent 复核 |
| DONE | 已完成，且完成证明与验证证据成立 |
| PARTIAL | 部分完成，但仍有未完成范围 |
| BLOCKED | 被阻塞，无法安全继续 |
| SKIPPED | 明确跳过或延期 |
| INVALIDATED | 当前运行态已失效，必须重新确认 |

状态枚举只能由 Skill Kernel 正式定义。本文件不得临时新增 Human Gate 或 Acceptance Gate 状态。

禁止新增：

```text
WAITING_HUMAN_ENVIRONMENT_PREPARATION
WAITING_ACCEPTANCE_ENVIRONMENT_CONFIRMATION
HUMAN_GATE_ENTERED
```

除非该状态已经在 Skill Kernel 中正式定义。

## 2. 状态流转

```text
TODO
-> IN_PROGRESS
-> WAITING_VALIDATION
-> IN_REVIEW
-> DONE
```

异常流转：

```text
TODO -> BLOCKED
IN_PROGRESS -> BLOCKED
WAITING_VALIDATION -> BLOCKED
IN_REVIEW -> PARTIAL
IN_REVIEW -> BLOCKED
IN_REVIEW -> SKIPPED
PARTIAL -> IN_PROGRESS
BLOCKED -> IN_PROGRESS
SKIPPED -> TODO
TODO -> INVALIDATED
IN_PROGRESS -> INVALIDATED
WAITING_VALIDATION -> INVALIDATED
IN_REVIEW -> INVALIDATED
PARTIAL -> INVALIDATED
BLOCKED -> INVALIDATED
```

禁止流转：

```text
TODO -> DONE
IN_PROGRESS -> DONE
WAITING_VALIDATION -> DONE
BLOCKED -> DONE
SKIPPED -> DONE
INVALIDATED -> DONE
```

## 3. 状态进入条件

### TODO

进入条件：

- 任务来自正式源落地清单。
- 已写明目标、来源、所有权、依赖、验证方式和完成证明。
- 尚未开始执行。

### IN_PROGRESS

进入条件：

- 前置依赖已完成，或被明确跳过且记录原因和影响。
- 所有权边界清楚。
- 不与其他并行任务冲突。
- 不存在高风险未确认项。
- Planning Handoff Intake 与 execution constraints 有效。
- 当前 TASK 位于 `execute_only`、`resume_only` 或 `reexecute_affected_part`，且 contract revision 与 Handoff 一致。
- 实现承接策略已确认，稳定业务命名与禁止命名已记录。
- 当前 TASK 的实现合同完整，参数状态无 `blocking_open`。
- UI TASK 的 Frontend Contract Intake 与 Per-Task Frontend Binding Gate 已通过，精确 Prompt/PAGE/UI-MOD/UX-SCN/ASSET revision 可解析。
- 涉及依赖变更时 Dependency Governance Gate 已通过。

### WAITING_VALIDATION

进入条件：

- 实现动作已完成。
- 已记录实际改动文件。
- 已确认不存在架构/合同偏差；存在时必须转入 `BLOCKED`。
- 当前实现单元的局部检查与主 Agent 实现复核已完成。
- 等待全部 scope 内实现物化后，由本期唯一 Required Validation Matrix 统一执行正式验证。

`WAITING_VALIDATION` 是“实现已完成、等待本期验证”的稳定状态，不是单个 TASK 的正式闭环。不得为了让一个 TASK 提前 `DONE` 而重复运行本期 Matrix。

### IN_REVIEW

进入条件：

- 本期 Required Validation Matrix 已统一执行，当前 TASK 映射的项已有该次本期验证证据；只有 `optional | not_applicable` 项允许记录不可用原因。
- 任一 `required` 项不可执行、失败、阻断或缺失时转入 `BLOCKED`，不得进入 `IN_REVIEW`。
- 验证结果已写入 `Phase Runtime Directory/validation-results.md`。
- 如使用 subAgent，subAgent 输出已返回。
- 等待主 Agent 复核是否可采纳。

### DONE

进入条件：

- 完成证明成立。
- 本期正式验证已完成；当前 TASK 映射的所有 `required` 验证均有当前 matrix revision 下的最新 `passed` 证据，全部成功后置条件成立。
- optional 验证不可用时已记录原因；不存在用 optional 结果补偿 required 缺失的情况。
- 主 Agent 已复核。
- 无未处理高风险偏差。
- `execution_constraint_validation.result = passed`。
- 已同步正式执行记录。

以下情况即使实现文件存在、类型检查通过或主 Agent 已复核，也不得 `DONE`：

```text
required_validation_missing
required_validation_failed_or_blocked
required_validation_not_run_or_skipped
required_postcondition_not_proven
validation_evidence_matrix_revision_stale
```

### PARTIAL

进入条件：

- 任务只完成部分范围。
- 剩余范围明确。
- 风险和影响已记录。
- 后续处理路径明确。

### BLOCKED

进入条件：

- 高风险不确定项未确认。
- 上游计划冲突。
- 依赖缺失。
- 验证命令不可确认且无替代证据。
- Required Validation Matrix 不完整、当前 TASK 映射缺失，或 required 验证失败、阻断、未运行、后置条件未证明。
- 所有权边界冲突。
- 继续执行可能破坏接口、权限、状态、数据或共享环境。
- 业务/合同参数缺失或为 `blocking_open`。
- 实现承接位置不成立，或新业务域缺少正式架构依据。
- 架构/合同偏差等待上游确认。
- 依赖版本、官方来源或兼容性无法确认。

### SKIPPED

进入条件：

- 明确不做或延期。
- 已写明跳过原因。
- 已写明影响范围。
- 已写明后续处理方式。
- 已同步执行记录和决策记录。

### INVALIDATED

进入条件：

- 正式计划变化。
- Planning Handoff 或 execution constraints 变化。
- Planning baseline/change revision 或 execution selection 变化且当前 TASK 确实受影响。
- 接口/状态/权限/数据模型变化。
- Runtime 恢复失败。
- context-version 冲突。
- 上游确认后正式计划、Planning Handoff 或 execution constraints 发生变化。
- Runtime Kernel 变化。

进入 `INVALIDATED` 后：

```text
停止执行
-> 重新读取 Source of Truth
-> 重新生成 Runtime Context
-> 按新 Handoff 队列只重新确认受影响 task
```

不得把 `completed_locked`、未受影响的 `resume_only` 或 carried-forward pending `execute_only` 无条件标记为 `INVALIDATED`。

## 4. task.md 结构

```text
task.md = Static Task Definition + Current Task State Table
```

### Static Task Definition

每项仅保留六项信息，重复内容用可解析的版本引用。

| ID | 来源与队列 | 目标和完成条件 | 修改范围和负责人 | 前置依赖 | 验证引用 |
| --- | --- | --- | --- | --- | --- |
| TASK ID | 13 TASK + revision + disposition | 可观察结果 | 文件或模块边界 | 前置 TASK 或无 | 基线交付单元和 Matrix ID |

从引用解析稳定业务概念、承接位置、命名限制、参数委托和执行约束。按需附依赖变化、能力、UI 或补丁依据。引用失效或缺失即阻断。UI 从 13 和 Handoff 的 `frontend_experience_binding` 对账 ID 与 revision，只有 `passed` 可实施。

### Current Task State Table

```md
## Current Task State Table

| task_id | status | execution_ref | validation_ref | review_status | blocker | last_updated |
| --- | --- | --- | --- | --- | --- | --- |
```

规则：

```text
task current status must be updated only in Current Task State Table
static task definition must not contain mutable status
old status snapshot must be overwritten, not duplicated
patch task must also use Current Task State Table
```

## 5. 状态更新规则

- 状态变更必须按状态机流转。
- 正常推进只更新当前状态，异常时写明原因。
- 当前状态只能更新在 `Current Task State Table`。
- Static Task Definition 不得写入 mutable status。
- 旧状态快照必须覆盖，不得追加复制。
- 进入 `WAITING_VALIDATION` 必须已有实际改动记录。
- 进入 `IN_REVIEW` 必须已有验证记录。
- 进入 `DONE` 必须已有完成证明和主 Agent 复核。
- 进入 `BLOCKED` 必须写明阻塞项和解除条件。
- 进入 `SKIPPED` 必须写明原因、影响和后续处理。
- 进入 `INVALIDATED` 必须写明失效原因、invalidated-by 和重新确认路径。
- `PARTIAL` 不能作为最终成功状态。

## 6. 证据

任务表指向 `validation-results.md` 中的证据和正式执行记录。上下文只保留恢复指针。异常记录原因、影响和下一步。
