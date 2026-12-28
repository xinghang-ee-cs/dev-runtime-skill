---
name: long-task-orchestrator
description: 执行已确认的 Planning Handoff、恢复在途开发、处理 Testing 回传的精确补丁或 bugfix-case/v1。实现并自动验证当前范围，向 Testing 移交本地测试条件。单个任务即可启动。
---

# Long 开发执行

通用 Skill 在用户目录共用。首次写入前从目标项目执行 `python "$HOME/.agents/.runtime-skills/runtime-skills.py" init-project --project . --artifact <本期运行目录>/`，按需重复 `--artifact` 指定新增交接、验证记录等非源码产物。工具缺失时用 Git 本地排除规则精确登记。用 `git check-ignore` 核实，保留源码、测试代码与既有跟踪状态。混合目录仅排除具体产物。只读时不写。

## 选择入口

- 正式开发按 [优先级](references/00-runtime-priority-rules.md) 和 [准入检查](references/landing-checklist-preflight.md) 核对当前合同。只在有实现授权时写入，不按任务数量拆分或凑数。
- 已确认的 `bugfix-case/v1` 直接走 [精确补丁](references/bugfix-patch-runtime.md)，按 Case 和原合同限定范围，无需恢复活动期次。Testing 回传见文末。
- 输入缺失、冲突、Runtime 污染或授权不明时停止受影响工作，说明原因和解除条件。全局合同、队列或 Runtime 不可靠时停整个期次。

- 只接受当前有效且已确认的 `handoff_type: execution_ready` 与 `requires_execution_handoff: true`。
- 初始/增量 Handoff 必须按 canonical Gate 对账 `planning_baseline_revision`、可选 `active_change_revision`、六类互斥 TASK 队列、`prohibited_actions`、`execution_constraints` 和正式文档路径。
- `execution_prerequisite_readiness` 必须显式为 `before_long_status: passed`且 `unresolved_before_long: []`；Long 只消费引用与聚合结果，不复制配置正文、不读取秘密值，不把 `before_cloud_test | before_release` 误当当前阻断。
- 只有 `execute_only | resume_only | reexecute_affected_part` 可进入执行；`context_only | completed_locked | cancelled` 不得生成可执行任务。
- Planning ID 只作追踪，不得变成代码、Schema、API、权限、状态、配置、迁移或测试命名；实现使用稳定业务概念。

- Execution and Integration Record 可按 Handoff 写入执行事实；Acceptance and Retrospective Record 对 Long 始终是 `read_and_reference_only`。缺失任一正式记录文件时停止并回写 Planning，禁止 Long 创建占位验收文件。

## 执行

1. 按 [上下文生命周期](references/context-lifecycle.md) 初始化或恢复 [当前上下文](references/current-runtime-context.md)。期次目录只存执行状态，Skill 目录只存规则。`task.md` 只索引已确认的 SoT。
2. 只读 `.runtime/project-environment/project.md`、`.runtime/project-environment/local.json`，部署相关按需读取 `.runtime/project-environment/servers/<target>.json`。缺失或过期由 `project-environment` 刷新，未安装时只核实当前必要事实。不得自行连接服务器、复制环境档案或部署。按 [执行基线](references/project-execution-baseline.md) 绑定交付单元和必验矩阵。
3. 按 [任务状态](references/task-state-machine.md) 和 [执行流程](references/task-execution.md) 依次实现。普通私有实现细节自行处理，合同参数遵循明确委托。仅涉及依赖变更时执行依赖治理。只有存在共享边界或并行需求才查 [拓扑](references/system-topology.md)，获准委派才查 [委派规则](references/delegation-rules.md)。
4. 页面与交互交给同级 `ui-ux-implementation` 的 `SKILL.md` 和 `references/frontend-experience-execution.md` 实现与核验。缺失时暂停对应 UI 工作。非 UI 任务跳过。Long 负责合并证据、复核与交接。

## 验证和交接

按 [验证门禁](references/validation-gates.md) 和 [结果与交接](references/validation-results.md) 核对 `required_validation_matrix_current_and_complete`、`all_required_automated_validation_passed`、`local_runnable_gate_passed`。

在任何 `ready_for_local_test | ready_for_local_retest` 之前，Long 必须在 Context 绑定的当前期次路径写入 Handoff，并确保：

- `runtime_epoch`、`planning_handoff_ref`、Planning/change revision、TASK contract revision、Matrix revision 和 effective validation ids 均可解析且彼此一致。
- 当前必需自动验证只能在最新有效证据全部通过时进入 `automated_passed`；失败、跳过、过期或缺失不得放行。
- `manual_required[].planning_test_refs` 与 Baseline `completeness_audit` 完全对账；人工、真机、云端、外部能力和最终验收仅移交 Testing，不得在 Long 写成通过。
- `acceptance_status: not_started`且 `owner_runtime: testing-layer-runtime`；Long 只引用正式验收记录路径。
- Handoff 写入后必须通过 `scripts/validate-long-readiness.sh`（Windows 使用同目录 `.ps1`；均调用唯一 Python 核心）的确定性对账；未通过时不得声明 ready。

只通过粗粒度前向状态机推进阶段；同一阶段内按既有依赖图并行，不为命令、图片或单项测试建立微状态。阻断停留在当前阶段，Planning revision 或 patch 形成新 cycle，不倒拨旧 cycle：

```bash
bash <long-skill-path>/scripts/validate-long-readiness.sh <runtime> --advance-workflow preflight
bash <long-skill-path>/scripts/validate-long-readiness.sh <runtime> --advance-workflow execution
bash <long-skill-path>/scripts/run-long-validation.sh <runtime> --requirement-id <REQ-ID> --validation-id <VALIDATION-ID> --attempt <N>
bash <long-skill-path>/scripts/validate-long-readiness.sh <runtime> --advance-workflow completion_validation
bash <long-skill-path>/scripts/validate-long-readiness.sh <runtime> --advance-workflow ready_for_local_test
bash <long-skill-path>/scripts/validate-long-readiness.sh <runtime> --expect-ready --write-receipt
```

Windows 用同参数调用 `.ps1`。所有 scope 内实现完成后，仍在 `execution` 阶段以“本期”为唯一正式闭环，为每个 required Matrix 项调用 runner，并把 execution receipt 绑定进 Validation Entry；TASK 局部检查不替代该验证，任一 probe 失败不得自写 `passed`。Patch 使用 `--advance-workflow patch_execution --cycle-kind patch --new-cycle` 开新 cycle，再依次进入 `patch_validation`、`ready_for_local_retest`；通常从 ready 开启，若进入 validation 后才发现必须修正，也从当前阶段新开 patch cycle，不回退旧 cycle。Receipt 是交给 Testing 前的最后一次写入；生成后任何 Runtime、合同、source 或证据变化都必须开启新的前向 patch cycle。阶段内任务可按既有规则并行，但同一 Runtime 的阶段迁移只由主 Runtime owner 串行调用。任一命令失败时保持当前阶段、记录 blocker；禁止手改 `long-workflow-state.json`、跳级、回退、归档或交接。

迁移命令表示“进入目标阶段”：进入 `execution / patch_execution` 时只要求执行合同和 Matrix 已可执行，允许交付文件仍为 `planned_in_confirmed_task`；实现完成后进入 `completion_validation / patch_validation` 才强制完整 source roots、机器计算 revision 和持久证据全部存在。不得用最终产物门禁阻止全新项目开始实现，也不得把 planned binding 直接带入 ready。

先运行默认模式核对候选结果，再迁移 ready 并核对状态与时间戳。完成必要回写后才执行最后一条命令。失败时记录 `blocked` 和证据，清除无效就绪时间，不移交。成功即停止，报告改动、验证结论和待验事项。

## Testing Feedback Patch Runtime

当 testing-layer-runtime、人工本地测试或用户反馈确认存在实现缺陷，或已明确交接仓库测试代码/测试入口/CI 配置的测试缺陷时，long-task-orchestrator 可以按下述准入重新进入 patch runtime。

进入 Patch Runtime 前必须先消费上游的 Execution/Test Change Triage 结果，或按同一分类协议形成可审计判定：

```text
implementation_defect + current Planning contract remains valid -> fix_in_execution
test_defect + repository test/CI change + current contract valid -> fix_in_execution (test-only patch)
test_defect limited to test data/transient config/evidence/Testing Runtime -> return_to_testing
planning_gap -> reopen_current_planning
requirement_change -> reopen_current_planning
design_drift changing architecture/API/data/permission/state/UI/acceptance contract -> reopen_current_planning
deferred_improvement -> defer_or_reject_per_confirmed_disposition
```

只有 `fix_in_execution` 可以进入 Patch Runtime。需要 `reopen_current_planning` 时必须停止实现，交回 planning-layer-runtime 生成新的增量 Handoff；不得用 Patch 掩盖 Planning 缺口、需求变化或合同变化。

`test_defect -> fix_in_execution` 只承接 Testing 明确列出的仓库测试代码、测试入口与 CI 配置 allowlist；handoff 必须包含现有合同来源、缺失/失败断言、回归目标和当前 revision。沿用完整 Patch TASK、依赖治理、受影响验证、Long Handoff 和 `ready_for_local_retest`，禁止改业务实现或默认为 `implementation_defect`。必须改业务代码或正式合同时先停止并重新 triage；不能用 test-only patch 扩权。Testing 数据/临时配置/证据/Runtime 修正仍返回 Testing。

保留旧证据，按相同任务定义与校验流程执行，依赖变化重新核验。只重跑受影响项和其他失效项，完整矩阵仍须有效。
