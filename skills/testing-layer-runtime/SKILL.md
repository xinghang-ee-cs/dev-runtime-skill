---
name: testing-layer-runtime
description: 通用测试治理 Skill。用于 Long 交接后的联合测试、线上运行测试、部署验证、系统风险覆盖与 CI 回归对账，以及 Bugfix 定向验证、生产复验和同类型问题闭环。负责测试设计、证据与验收，不负责业务实现、改写需求合同或直接部署发布。
---

# Testing 业务验收

仅在获准写入时，在目标项目用 `python "$HOME/.agents/.runtime-skills/runtime-skills.py" init-project --project . --artifact <本期测试运行目录>/` 精确排除新建的非源码产物。证据、报告和 Case 在其他位置时重复 `--artifact <相对路径>`，混合目录只指定具体文件。工具不可用时用 Git 本地排除规则，执行 `git check-ignore` 核实。保留项目源码、自动化测试代码与既有跟踪状态。

先确定入口。输入 `bugfix-case/v1` 时只按 [定向复验](references/06-bugfix-verification.md) 在 Case 目录工作，运行 `scripts/validate-bugfix-case.sh`（Windows 用 .ps1），关闭前加 `--expect-state closed`。上线后须复验原问题并检查同类型问题，未完成时明确提示下一步。其余期次按下列三步执行。

## 1. 分析范围

- 读取 Planning Handoff 指定的 Test and Acceptance Plan、当前 FLOW 和 Long 的 `testing-handoff.md` 或 `long-runtime-testing-summary.md`。结合 [核心规则](references/01-test-runtime-core.md) 与 [存储和命令](references/05-test-writeback.md) 核对期次、写入目录、合同版本和有效证据。`required_validation_gate.result` 必须为 `passed`，校验 Long v2 凭证、每项 machine execution receipt 和来源摘要。缺失、失效或冲突退回 Long，不在 Testing 补跑掩盖。
- 优先沿用 Planning 的 draw.io 图，从入口、动作、判断分支到可观察终态映射 FLOW、TEST 和已通过证据。没有图就用正式合同，图与合同冲突交 Planning 澄清。有效 Long 自动化批量继承，只有环境、证据、结果失效或用户要求时才按范围复测。
- 只读 `.runtime/project-environment/project.md` 与 `.runtime/project-environment/local.json`，按需参考 `.runtime/project-environment/servers/<target>.json`。缺失或过期交 `project-environment`，没有该 Skill 时仅核实必要事实。不得自行连接服务器或维护副本，快照不能证明当前部署就绪。
- 根据变更和项目特征按 [风险规则](references/07-system-risk-testing.md) 选择检查，仅加载匹配的 Profile。除主流程外检查适用的非法输入、重复提交、并发、权限隔离、中断恢复、数据一致性与生命周期。依据已确认业务规则推导断言，缺少产品决策交回 Planning。内部形成计划，无需用户逐项审批。

## 2. 自主执行，按场景补验

1. 先执行获准且安全的业务与联合验证。使用已有工具操作浏览器或客户端，核对真实状态、响应及数据结果。页面按 05 和 Handoff 绑定的版本验收，可只读 `ui-ux-implementation` 对照交互。截图辅助判断，不能单独证明流程成功。
2. 每个正式 `item_type` 独立记录结果和证据。同环境、无依赖冲突的自动化可批量写入。用 `--worklist` 查看自动、人工、等待和中断项，先恢复再推进。该命令不执行测试，也不授予权限。
3. 仅将真人身份确认、物理设备、主观体验等无法可靠代办的观察交给用户。按 [场景引导](references/03-evidence-format.md) 合并连续操作，一次说明角色、入口、步骤和观察点。接受自然语言或截图，只补问缺失信息。分支依赖、敏感操作或不可逆动作分开处理。
4. 涉及真实环境或风险动作先读 [操作边界](references/04-destructive-boundaries.md)。有部署目标才按 [环境规则](references/02-test-environment-gates.md) 核验目标、组件、配置、授权范围与前置依赖，在准确版本复验。禁止自行部署、迁移、修改生产数据、读取秘密或发起未经批准的压测与破坏性动作。
5. 失败时先区分实现、测试、需求或设计问题。测试数据或记录错误由 Testing 在权限内修正，代码和 CI 缺陷交 Long，合同变化交 Planning。保留有效证据，只重验受影响路径与相邻风险。不得修改业务代码、正式合同或以修改测试标准换取通过。

## 3. 统一反馈

- 日常仅报告需要用户行动的阻塞或场景。最终运行 `scripts/validate-testing-runtime.sh <runtime> --expect-final`（Windows 用 .ps1）。未通过时报告失败或阻塞与缺口，禁止宣告验收通过。上线流程仅按需生成 release handoff，不批准发布。
- 默认一次说明本次验证了什么、哪些通过、具体问题及影响、未测范围和下一步。区分继承、本地实测、人工确认及实际部署环境。没有部署时明确标注，不把预发布当成生产。
- 按 `user-interaction-profile` 已有偏好调整表述。确认有开发经验且未表明偏好时，结论后最多提供一次可选的详细报告入口，用选择框展示“查看技术证据 / 只看结论”。未安装、未知或非开发者默认简报，不要求补填画像。用户主动要明细时直接给出。
