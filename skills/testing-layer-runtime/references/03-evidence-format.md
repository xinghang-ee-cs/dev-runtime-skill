# 测试证据与场景引导

## 自动化证据

Testing Runtime 默认不重新执行 long-owned 自动化测试。继承 long 自动化结果时必须包含：

```text
功能/用例：
自动化验证：已继承
来源：long testing handoff
status：reused_from_long
evidence_refs：
writeback_status：updated
无需重复执行：是
```

只有满足允许重新执行条件时，自动化重跑报告才必须包含：

```text
命令：
工作目录：
开始时间：
目标用例：
关键输出摘要：
退出码：
结果：
证据文件：
跳过项：
```

不要粘贴超长日志；保留失败断言、错误栈关键行、截图路径、trace 路径或测试报告路径。继承 long 结果时只引用 long evidence，不复制完整日志。

## 截图与页面分析

本地或服务器页面测试必须说明：

```text
页面/URL：
视口/设备：
PAGE / UI-MOD contract revision：
UX-SCN revision：
对照 ASSET-ID@revision：
登录状态：
操作路径：
截图路径：
可见内容：
交互反馈：
业务断言：
布局与遮挡：
异常提示：
结论：
```

截图只能证明可见状态，不能单独证明业务流程通过。必须结合数据、接口响应、状态变化或人工内容。

截图证据必须服务业务、交互或已确认的前端合同断言。不得生成脱离 Planning TEST、PAGE/UX-SCN/ASSET revision 的模糊“对照 UI 图”卡；Long 明确移交且 Planning 已定义的视觉一致性、真机响应式、复杂 UX 或可访问性观察项可以生成独立人工项，但必须写明设备/视口、进入路径、操作、预期可见状态、对照 revision、允许差异与通过条件。

## 业务旅程与端到端证据

每条关闭 FLOW requirement 的证据必须说明：

```text
FLOW / TEST 引用：
环境：local | deployed
environment_revision_ref：
合法业务入口：
角色 / 账号 / 租户：
前置业务事实：
真实业务动作：
关键中间断言：
可观察终态：
反向或恢复分支（适用时）：
结果记录引用：
证据索引引用：
```

规则：

- 本地证据优先引用 Long Handoff 中与同一 FLOW/TEST 对应的有效业务或 E2E validation id；单元、组件、接口片段、类型检查或构建证据只能补充，不能单独关闭旅程。
- 本地 required FLOW 的 evidence revision 必须匹配当前 Long readiness receipt 冻结的 repository revision，且 `path` 解析到真实非空持久化文件；只写 `passed`、虚构 revision 或不存在的路径不得关闭旅程。
- 云端结果必须通过 `environment_revision_ref` 引用 `test-state.json#current_deployment_revision`；证据索引中的目标环境、部署/组件 revision 与 `runtime_configuration_identity` 必须精确匹配。代码或镜像不变但运行配置身份变化时，旧证据仍然失效。只有 URL 可访问、进程健康或单接口成功不能替代从业务入口到终态的证明。
- 同一证据可以覆盖多个明确断言，但 `test-plan.md` 中每个 FLOW 仍须分别引用；不得用“整体测试通过”覆盖未映射旅程。
- Planning/Long 合同或本地代码 revision 变化后，按真实影响标记本地证据失效。部署身份变化必须执行 `05-test-writeback.md#deployment-revision-reconciliation-gate`；历史证据保留用于闭环追踪，但只有当前完整部署身份的 new attempt/new evidence 才能关闭 required 云端旅程。

## 证据与测试项绑定规则

`05-test-writeback.md` 唯一枚举的每个正式 `item_type` 都必须独立关联证据或明确的证据缺失原因；本文件不复制另一份类型清单。

### 证据最低要求

根据测试项类型和状态，证据最低要求如下：

| 状态 | 证据最低要求 |
| --- | --- |
| `reused_from_long` | `source_validation_id` + Long readiness receipt 证据索引 |
| `verified` | 至少一个证据引用 |
| `verified_by_user_report` | 用户自然语言反馈或截图 |
| `failed` | 失败描述 + 相关截图或日志 |
| `blocked` | 阻塞原因描述 |
| `blocked_by_dependency` | 具体阻塞的依赖项 ID |
| `evidence_insufficient` | 缺失证据描述 + 已具备证据引用 |
| `interrupted_pending_reconcile` | 中断时已有证据引用（如有） |
| `deferred` | 延期原因描述 |

### 证据索引关联

`test-results.md` 的 evidence 段中的每个证据必须关联到具体 `item_id`，并采用 `05-test-writeback.md#证据字段` 的唯一 schema。每个持久文件必须记录 `content_sha256`，由校验器重算后完全匹配。业务旅程 result 的 `covers` 必须包含对应 Planning TEST，证据 `flow_refs` 必须包含被关闭 FLOW。云端证据必须包含目标环境、revision kind、精确 revision、FLOW 引用、有效性和失效来源；本地证据必须绑定可重建的本地代码/公开配置 revision。

不允许存在无法关联到 `item_id` 的游离证据条目。

### 证据缺失处理

若测试项缺少必要证据：

1. AI 必须追问缺失观察点，只问一个当前缺失事实。
2. 用户提供后，立即在 `test-results.md` 一并更新结果与证据。
3. 若用户无法提供，则将该测试项标记为 `evidence_insufficient`。
4. `evidence_insufficient` 不得静默跳过，必须在 `test-results.md` 中记录 `evidence_missing_reason`。
5. 最终报告中必须明确列出 `evidence_insufficient` 项。

### 证据复用记录

复用已有证据覆盖多个测试项时，每个被覆盖的测试项必须独立记录：

```yaml
# test-results.md 中 TEST-P7-PERM-001 的记录
item_id: TEST-P7-PERM-001
status: verified_by_user_report
evidence_reuse: true
covered_by:
  - MANUAL-OP-001
evidence_missing_reason: null
```

若复用证据但缺少某个特定断言，只补记录缺失观察点：

```yaml
item_id: TEST-P7-PERM-001
status: evidence_insufficient
evidence_reuse: true
covered_by:
  - MANUAL-OP-001
evidence_missing_reason: 非组长页面是否没有提交入口
```

## 场景引导

先查同版本、同角色和前置条件的有效证据。仅对无法自主验证的部分发出一组简短操作，写清角色、入口、目标、连续步骤、观察点和反馈方式。不要用户填写用例表、提供密钥或理解内部编号。遇到决定后续路径的反馈、权限切换、真实扣款或不可逆动作时暂停，按风险边界单独处理。

例如在隔离测试环境里，以普通用户打开测试订单，申请模拟退款，再回到列表。请观察订单状态和退款入口是否变化，直接描述结果即可。若只反馈了状态，先记录状态，再仅追问入口。此例不授权任何真实退款。

分清所见、用户报告和推测。设备、视口或 UI 版本影响结论时绑定相应事实。用户说“都可以”但未明确观察范围时，不把未观察断言推定为通过。

## 反馈

按入口的统一反馈规则汇报。问题说明复现条件、实际表现、预期依据与影响，技术明细按需附上证据路径、FLOW 覆盖、版本与修复去向。覆盖计数按唯一测试项统计，复用同一操作不重复计数。
