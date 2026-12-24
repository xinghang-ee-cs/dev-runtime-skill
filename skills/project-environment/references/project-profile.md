# 项目公共环境格式

仅由 project-environment 更新项目根目录的 `.runtime/project-environment/project.md`。按需填写有依据的项，时间为 UTC，路径相对项目，关键事实引用来源。命令只保存无秘密值的调用入口，禁止复制内联凭据或完整配置。

`deployment_identity` 只在没有可靠身份时识别一次。部署方式或绑定改变时更新 revision，不得每期重复询问。只存默认目标的脱敏逻辑标识，多目标使用独立服务器快照，不据此猜测本次目标。测试的真实部署版本由 Testing 维护。
`runtime_observation` 只记录既有受控渠道给出的项目级脱敏汇总及时间窗。不采集日志正文、逐点数据或业务数据。没有明确证据时状态为 unavailable，不能从主机总资源推断项目容量。

```yaml
profile_status: uninitialized
revision: 1
observed_at:
evidence_refs: []
deployment_identity:
  status: <known | unknown>
  mode: <local | docker | cloud | hybrid | unknown>
  environment_ref: <脱敏稳定标识或 not_available>
  confirmed_at:
  relocation_revision: 0
runtime_observation:
  status: <current | stale | unavailable>
  observation_window: <起止时间或 not_available>
  source_export_refs: []
  project_process_extremes:
    cpu_peak_and_sustained_windows: []
    memory_baseline_peak_end_and_growth: []
    restart_or_stall_windows: []
  database_connection_extremes: []
  frontend_load_summary: []
  verified_concurrency_envelope: <已验证范围或 not_available>
  anomaly_windows: []
  generated_at:


workspace:
  structure: null
  root_path: .
  package_managers: []
  languages: []
  workspace_tools: []
  root_scripts:
    build: null
    test: null
    lint: null
    typecheck: null
    verify: null

components: []

persistence: []

contracts: []

ci_cd:
  enabled: null
  platforms: []
  workflow_paths: []
  capabilities: []

validation_commands:
  broad_verify: []
  build: []
  test: []
  lint: []
  typecheck: []
  coverage: []
  schema_validate: []
  contract_validate: []
```

## 条目结构

`components` 支持任意数量的客户端、后端服务、worker、CLI、共享包或其他组件。每个条目按仓库事实使用以下字段；不存在或无法确认的字段保持 `null` 或空列表，不得猜测：

```yaml
- id: null
  type: null
  path: null
  language: null
  framework: null
  runtime: null
  build_tool: null
  router_or_entry: null
  state_management: null
  validation_tool: null
  test_runners: []
  scripts:
    build: null
    test: null
    lint: null
    typecheck: null
    coverage: null
```

`persistence` 支持多个组件、数据库或其他持久化方案：

```yaml
- id: null
  component_id: null
  database: null
  orm_or_client: null
  schema_paths: []
  migration_paths: []
  generated_paths: []
  validation_commands: []
  migration_commands: []
  execution_policy: explicit_confirmation_required
```

`contracts` 支持多个公共契约来源：

```yaml
- id: null
  component_ids: []
  type: null
  paths: []
  generation_commands: []
  validation_commands: []
```

`validation_commands` 的数组项使用 `{ component_id, cwd, command }` 记录真实命令；工作区级命令的 `component_id` 使用 `workspace`。只记录项目实际存在的命令，不记录单次运行结果。

## 初始化与维护规则

- 单项目、多组件、monorepo、多语言、多持久化、多测试框架和多 CI workflow 都使用同一结构，不预设固定前端、后端或工具槽位。
- 初始化完成且关键事实已由仓库证据确认后，将 `profile_status` 改为 `initialized`；存在未确认字段时在执行报告中说明，不把推测写入档案。
- 只有稳定项目事实变化时才更新项目级副本；临时范围、权限、验证与验收状态留在消费方。
- 数据库或持久化执行默认要求用户明确确认目标、环境和具体命令；本 Skill 不因档案中存在命令而自动执行。
