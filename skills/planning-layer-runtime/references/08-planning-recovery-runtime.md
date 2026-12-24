# 规划恢复与变更

普通续接只读业务评审恢复与 §1，涉及交接再读 §2。只在范围或合同确实变化时加载 §4–6。

## 业务评审恢复

优先回读 04 的 business_review 和当前交互。校验图、范围版本、实际决策引用和已应用反馈。已知选择不重复提问。未完成内部核对时从首个未核对项继续，不展示文档。交接准备完毕后按 10 §0 处理选择。已记录 prd_presented_revision 时恢复原反馈目标，不重发 PRD。只有待发送且未实际展示时才补发，状态不明先核实发送记录。范围变化时使相关确认和执行授权失效，按 00 §4 只展示差异。旧期次无镜像时保持原确认方式，不自动转为委托。已交接且获准开发时按 Long 自身检查点恢复，禁止重复执行。

## 1. 中断恢复

只读取本期检查点、对应正式文档和必要的决策引用。先校验当前阶段、范围、待处理目标及版本。保留旧版有效事实、授权和已经完成的工作。旧版 recorded / validated 反馈先按 10 §0.2 应用到原目标，已生效则不重放。无可用状态时从真实文件和已确认的决策重建最小进度，缺失的授权不得推断。已明确的问题不重复问，过期或冲突的事实才重新核验。

装配中断时将计划职责和已落盘文档按路径、内容与版本对账，补回检查点尚未记录的有效草案，只生成缺失或失效项。用已有文档状态恢复内部核对顺序。普通续接不生成 Recovery Output，也不扫描全部历史日志。

05 设计资产收集恢复规则：

- 仅从 `design_asset_collection` 恢复当前 `asset_kind / collection_status / active_batch_id`，再读取 05 中对应 Prompt 与 ASSET 正文；不得从压缩摘要猜测用户正在生成 UI 图还是 UX 图。
- 按 `active_prompt_refs / active_asset_refs` 的持久化顺序恢复当前批次，再从 05 ASSET 的 `image_sequence` 恢复用户态图片序号；批次上限与重发顺序按 UI/UX 规则 11 §13 恢复，Prompt 用户态格式按 11 §4.1 渲染，图片确认展示格式按 11 §4.2 渲染。序号缺失、重复或与引用不一致时先阻断并修正 05，不得在恢复时临时重排。
- `collection_status: prompt_ready` 时，先核实已有任务、产物、授权和当前工具。按 11 §13 续接原批次，已有结果直接绑定，制作中或状态不明时不重复发起。只有需用户代做才发送完整提示词。
- `collection_status: awaiting_assets` 表示正在等待用户提供图片。恢复时保留已收到资产，只说明仍缺的 ASSET 映射；用户要求重发时从 05 输出同 revision Prompt，不另生成一份。
- `collection_status: reviewing_assets` 时，必须回读 05 中实际收到的路径、ASSET revision、覆盖状态和 known gaps，恢复 `design_asset_review_confirmation`，再按稳定 `image_sequence` 重新呈现本批全部 `review_pending` 图片后请求确认：当前工具支持图片展示时重新内联展示，不支持时依次恢复绑定当前 revision 的有效直接链接或自主定位信息。不得依赖压缩前的呈现、只恢复文字总结，或把“已上传”推断为 `visual_confirmed`。用户已经明确说明自行找到并确认当前 revisions 时优先应用该反馈并正常推进；只有真实位置或 revision 无法确定、用户无法找到或反馈无法绑定时才请求对应序号的最小补充，不要求用户重传其余有效图片。
- 收到尚未处理的图片反馈时，先把 `latest_feedback` 应用到原 `design_asset_batch`，再写 ASSET 路径与 `received / review_pending` 状态；不得将其视为对整份 05 的审批。
- UI 资产全部确认后才恢复 UX 图制作或提示词交付；PROMPT-UX 必须引用当前 `visual_confirmed` UI revision。若该 UX 已由现有 UI 图充分覆盖，按 05 的 `covered_by_existing_ui_assets` 恢复，不额外索要图片。
- Prompt、图片或确认 revision 不一致时只使受影响批次和下游草案失效；未受影响且已确认的 UI/UX 资产保持有效。

## 2. 交接与增量恢复

以 Planning Context 的执行判断为准，现有交接与恢复镜像应与之相符。候选决定不视为授权，冲突时仅暂停受影响项。

- Handoff 中的 `requires_execution_handoff`、`handoff_type` 必须与 Planning Context 一致。
- Document Assembly Plan 中的 `execution_handoff_decision` 必须与 Planning Context 逐字段一致；它只是恢复当前装配计划的同步字段，不是第二个决策来源。
- `current-interaction.yaml` 与 Planning Context 不一致，或 Document Assembly Plan 与恢复镜像不一致时，必须阻止恢复推进，回到 Planning Context 与本期恢复镜像修正。
- 增量恢复必须同时具备 `planning_execution_baseline_reference` 与 `active_change.decision_ref`。只读取 `decision_ref` 指向的当前 Change Set 快照，不扫描完整 decision-log 推导当前 revision。
- `active_change.change_status` 为 `closed` 或 `superseded` 时不得作为当前执行范围恢复；存在连续 Change Set 时只恢复当前 active revision，并通过快照中的 previous/supersedes 引用保留历史关系。
- `decision_ref` 必须使用 `<phase_planning_runtime_directory>/decision-log.md#decision_id=<DEC-ID>`，并唯一命中同时包含 Change Set 与 Recovery Output 的 Decision Snapshot。只命中文件、标题或时间戳时不得继续恢复。
- 当前 Snapshot 必须是相对冻结 Baseline 的累计有效增量；它已经包含仍有效前序 Change Set 的影响范围。Recovery 不读取 R2、R3 历史拼装当前状态，也不因 active 指针前移推断旧 revision 已 `closed` 或 `superseded`。
- 延期需求只从 `<requirement_pool_path>` 恢复；`current-interaction.yaml.discovery_checkpoint.relevant_requirement_pool_refs`、15 和 Handoff 只提供 `POOL-ID` 定位，不得包含第二份需求正文。Baseline 已冻结但 14/15 缺失时，仍恢复为框架派生阻断，不得恢复到 `handoff_prepared` 或执行入口。

## 3. 回流准入

执行、测试或验收反馈先按 07 §9.2 分流。实现缺陷和测试缺陷不重开规划。只有确认合同缺口、需求变更或实质设计偏移后，才按 02 判断准入，定位影响范围。不得自动扩大原范围。

## 4. 恢复输出（Recovery Output）

Recovery Runtime 必须输出：

```yaml
recovery_id:
trigger_source:
invalidated_items:
affected_documents:
affected_tasks:
affected_validation:
affected_capabilities:
recovery_stage:
recovery_action:
resume_condition:
blocking:
```

规则：

- 不允许自由格式。
- 不允许长篇解释。
- 不允许 AI 推理内容。
- 不允许自然语言总结。
- 与当前用户反馈有关的最小处理状态写回现有 `current-interaction.yaml` 字段；active Change Set 的完整 Recovery Output 必须与完整 Change Set 一起写入 `decision_ref` 指向的同一 Decision Snapshot。不得复制到 `current-interaction.yaml`，也不得为 Recovery Output 新增独立持久化文件。
- `affected_documents`、`affected_tasks`、`affected_validation` 是后续 Document Assembly、TASK 修订、14/15 框架修订和增量 Handoff 的硬约束；未列入者不得被重建、重置或重新执行。

## 5. SoT 失效传播（SoT Invalid Propagation）

当上游 SoT 修改时，必须传播：

- 下游文档失效
- Validation 失效
- Acceptance 失效
- 任务承接准备失效
- Capability Validation 失效

传播只作用于与 active Change Set 的 `added_ids / modified_ids / superseded_ids` 存在依赖关系的对象；`unaffected_ids` 必须保持有效。禁止把“存在上游变化”解释为整期全量失效。

示例：

```text
06 修改
-> 07 invalid
-> 08 invalid
-> 11 reopen
-> 13 reopen
-> 15 reopen
```

新增传播规则：

```text
PROJECT-CURRENT-BASELINE_CHANGED
-> 当前 Planning Context invalid
-> 00 invalid
-> 01 invalid
-> 02 invalid
-> 相关下游文档按依赖关系 invalid

FLOW-CONTRACT_CHANGED
-> 02 invalid
-> 03 invalid
-> 04 invalid
-> 05/06/07/08/11/13 按依赖关系 reopen

JOURNEY-OBJECT-MAP_CHANGED
-> 03 invalid
-> 06 invalid
-> 07 invalid
-> 08 invalid
-> 11 invalid
-> 13 invalid

FLOW changed
-> related SCN invalid
-> related MODULE coverage reopen
-> PAGE / UI-MOD / UX-SCN review reopen
-> related Prompt / UI Implementation / UX Interaction contracts reopen and raise revision when content changes
-> related assets marked review_pending or superseded
-> design_delivery_manifest and downstream bindings invalidated

SCN changed
-> related MODULE coverage reopen
-> related PAGE / UI-MOD / UX-SCN reopen

MODULE boundary changed
-> related PAGE / UI-MOD / UX-SCN reopen

global style changed（仅 replace_current 或受影响的 extend_current）
-> related PROMPT-PAGE / PROMPT-MODULE / PROMPT-UX reopen
-> only affected visual assets marked review_pending
-> affected PAGE / UI-MOD contracts and Manifest reopen

Prompt / PAGE / UI-MOD / UX-SCN / ASSET contract changed
-> changed item must receive a new revision; same-revision silent replacement forbidden
-> 05 design_delivery_manifest reopen
-> related 11 TEST reopen
-> related 13 frontend_contract_binding reopen
-> Handoff.frontend_experience_binding invalid
-> affected Long frontend_execution_snapshot invalid
-> affected UI TASK only enters resume/reexecute after a new valid Handoff

FLOW / DOMAIN 变化
-> 06 invalid
-> 07 invalid
-> 08 invalid
-> 11 reopen
-> 13 reopen

STATE / DATA FACT 变化
-> 07 invalid
-> 08 invalid
-> 11 reopen
-> 13 reopen

API Contract 变化
-> 08 invalid
-> 11 reopen
-> 13 reopen

PERM / Scope / Data Domain 变化
-> 07 contract review required
-> 11 reopen
-> 13 reopen

ARCH 决策变化
-> 关联 CAP review required
-> 关联 TEST reopen
-> 13 reopen

CAP 选型或关键前提变化
-> 关联 ARCH review required
-> 关联 TEST reopen
-> 12 风险 reopen
-> 13 reopen

TEST 设计变化
-> 13 测试任务 reopen
-> 后续测试与验收承接准备需要重新审查
-> 15 相关验收结果 reopen

FLOW / STATE / API / PERM 变化
-> 09 review required
-> 关联 CAP review required
-> 11 reopen
-> 13 reopen
-> 15 相关验收结果 reopen

RISK / DEP / OPEN 变化
-> 相关 TASK 需要重新审查
-> 相关 14 预置执行项需要重新审查
-> 相关 15 预置验收项需要重新审查

TASK 合同变化
-> 只使 active Change Set 对应的 14 预置执行项失效
-> 只使对应 15 预置验收项失效
-> 受影响且尚未填写真实事实的 14、15 占位标记 framework_rebuild_required
-> 未填写实际事实的受影响部分按新 TASK revision 重建或追加
-> 已由后续阶段写入的实际事实不得被 planning recovery 自动删除、覆盖或伪造
-> 未受影响 TASK / EXEC / TEST 保持原 ID、合同与状态
-> completed_locked TASK 不得重新进入执行队列
-> carried_forward pending TASK 保持 active，并继续进入新 Handoff.execute_only
-> 正在执行且未受影响 TASK 继续进入 resume_only
-> Handoff 需要在 Execution and Acceptance Framework Derivation Gate 通过后基于真实路径重新生成

验收标准、风险关闭条件或发布门禁变化
-> 15 对应预置验收项失效
-> 必须更新 15 框架后才能继续使用
```

禁止静默修复或全量重跑；必须记录 Change Set，并只处理明确受影响范围。

规则：

- 不得继续沿用已被 `superseded` 或 `invalid` 的受影响 task、测试映射或 handoff；未受影响和 `completed_locked` 内容必须继续保留。
- 旧 Handoff 被 `superseded` 只表示旧执行边界失效，不得因此丢失原 Baseline 中仍有效的未完成 TASK；新 Handoff 必须重新分类并完整承接 carried-forward pending 与未受影响 in-progress TASK。
- 必须重新读取当前有效 SoT，再继续后续文档。

- 禁止新增日志目录、独立事件系统或独立 Recovery SoT。
- 视觉资产变化若不改变业务动作、场景入口、异常恢复、资格或流程终态，不得反向修改 01/02。
- 视觉资产变化若导致主操作、进入条件、异常处理、旧入口处理或用户路径变化，必须回到 03；若影响合法业务旅程，则继续回到 01/02。
- Prompt、PAGE/UI-MOD、UX-SCN 或 ASSET revision 变化必须同步更新 05 Manifest、11 TEST、13 TASK binding 与 Handoff；不得只替换图片文件或只改 Handoff。
- 不得继续沿用旧接口兼容结论。
- 06/07/08 恢复时必须先读取当前有效 SoT，再恢复后续文档。
- 不得继续沿用已失效的受影响测试映射、任务合同、能力结论或架构绑定；未受影响结论不得被无条件重审。
- 09/10/11 恢复时必须先读取当前有效 SoT，再继续下游文档或运行时。
- 12/13/14/15 恢复时只处理 planning skill 内部的框架失效与重审标记，不定义其他 skill 的恢复行为。
- 14、15 未填写实际事实的预置项可以标记为 `framework_rebuild_required` 并按新合同重建；已经由后续阶段填写的事实不得由 planning recovery 自动删除、覆盖、伪造或回退。
- Recovery 不得出现“先有 14、15 才能确认 13”的恢复路径；14、15 只在 13 已确认后派生或重建未填写的预置项。
- Recovery Output 与 active Change Set 不一致时不得继续；必须收窄到两者交集或先修正影响分析，禁止扩大到完整 00–15。
- 原 TASK 结论错误时保留历史并设置 `contract_status: superseded`、`execution_disposition: cancelled`，再创建 `relation_to_previous: replaces | supersedes` 的替代 TASK；局部扩展时创建增量 TASK；正在执行的 TASK 只允许 `resume` 或 `reexecute_affected_part`。
- TASK 保护必须分开：completed 未受影响项为 `completed_locked`；尚未开始且未受影响项为 carried-forward pending 并允许 `execute`；正在执行且未受影响项允许 `resume`；纯背景项才是 `context_only`。

### 5.1 执行交接分支变化传播

本节复用现有用户反馈事务、Planning Context、文档状态和失效传播规则，不新增 Recovery 类型、Runtime 文件、日志或状态体系。

`planning_only -> execution_ready`：

```text
记录并应用用户反馈
-> 回写 Planning Context 中的 execution_handoff_decision
-> 同步更新本期 current-interaction.yaml
-> requires_execution_handoff: true / handoff_type: execution_ready / decision_status: confirmed
-> 使旧 Document Assembly Plan 失效
-> 使原 planning_only Handoff 与最终总结失效
-> 重新生成 Document Assembly Plan
-> 同步 document_assembly
-> 按新计划批量生成全部新增或受影响草案并更新 generated_documents
-> 依次确认新增或 reopened 草案；未受影响的已确认文档保持有效
-> 轮到 13 时运行三个 Gate 与适用的 UI/UX Execution Readiness Gate
-> 确认 13
-> 派生 14/15
-> 重建 assembled_documents、handoff_role_mapping 与 execution_ready Handoff
```

`execution_ready -> planning_only` 只有用户明确取消本期全部工程执行任务时才允许：

```text
记录并应用用户反馈
-> 回写 Planning Context 中的 execution_handoff_decision
-> 同步更新本期 current-interaction.yaml
-> requires_execution_handoff: false / handoff_type: planning_only / decision_status: confirmed
-> 使旧 Document Assembly Plan 失效
-> 重新评估实际适用文档
-> 使原 execution_ready Handoff 与最终总结失效
-> 重新生成 Document Assembly Plan
-> 同步 document_assembly
-> 按新计划只重建新增或受影响草案并更新 generated_documents
-> 依次确认 reopened 草案；未受影响的已确认文档保持有效
-> 重新生成 planning_only Handoff
```

若 13、14、15 已经生成：

- 不得静默删除历史文件。
- 按既有失效传播规则标记为不再适用或 `superseded`。
- 不得继续放入当前 `assembled_documents`、`handoff_role_mapping` 或 Handoff。
- 已由后续阶段写入的实际事实不得由 Planning Recovery 删除、覆盖或回退。

## 6. 恢复门禁（Recovery Resume Gate）

核实受影响项已修订并重验、未决阻断已消除后才继续。只依据当前增量决策引用读取对应快照，禁止用历史记录推断当前状态。

- Resume Gate 必须确认 Planning Execution Baseline 未被覆盖、Change Set revision 唯一、受影响清单已闭合、未受影响与已有真实事实均受保护，且增量 Handoff 可以明确允许执行范围。
