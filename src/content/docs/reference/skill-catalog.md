---
title: Skill 目录
description: 开发流程与沟通偏好 Skill 的用途、入口和规则源文件。
---

教程用于解释常见使用方式。实际执行必须先完整读取对应入口，再按照入口路由读取本次任务需要的 references。

## project-environment

本地项目索引与机器快照统一保存在 `.runtime/project-environment/`。可要求“只读刷新指定服务器的环境”，使用已授权连接，按目标隔离快照，不自动部署。

## ui-ux-implementation

按当前 Agent 的设计、读图、编辑和浏览器能力完成页面与交互。可直接交付设计稿、原型、源码改动或待应用补丁，换 Agent 时复用已确认版本和有效证据。受管 UI 任务由 Planning 引用设计规则，Long 调用实现与验证，Testing 按合同验收。

## user-interaction-profile

用户可以说“我做过后端，前端刚入门。以后先讲结论，前端术语第一次出现时解释一下”。本轮直接应用，明确要求记住时才尝试保存到项目私有的 `.runtime/user-interaction-profile/profile.yaml`。支持查看、更正和忘记。旧版 Planning 偏好仅按本人要求迁移。

[查看独立 Skill 入口](https://github.com/xinghang-ee-cs/dev-runtime-skill/blob/main/skills/user-interaction-profile/SKILL.md)。未安装或没有可用偏好时，规划仍能正常完成。

## planning-layer-runtime

- 用途：先用 draw.io 展示业务流程，再集中确认例外和范围。按需生成文档，开发前可选看一次整合 PRD。中断时从本期检查点继续，变更只重建受影响内容。
- 入口：[`skills/planning-layer-runtime/SKILL.md`](https://github.com/xinghang-ee-cs/dev-runtime-skill/blob/main/skills/planning-layer-runtime/SKILL.md)
- 不负责：写业务代码、执行测试、填写真实测试结果。

## long-task-orchestrator

- 用途：校验初始/增量 Handoff revision 并执行一个或多个任务；或消费 `bugfix-case/v1` 完成不限单元数的精确补丁。
- 入口：[`skills/long-task-orchestrator/SKILL.md`](https://github.com/xinghang-ee-cs/dev-runtime-skill/blob/main/skills/long-task-orchestrator/SKILL.md)
- 不负责：人工测试、真实设备验证、最终验收和上线批准。

## testing-layer-runtime

- 用途：复用 Planning 流程和 Long 证据，自主验证业务与异常分支，按场景补验后统一反馈；同时负责 Bugfix 定向验证、原 Bug 生产复验和上线后同类型问题验证。
- 运行态：所有期次状态、证据、队列和恢复数据写入项目绑定的 `<phase_testing_runtime_directory>`；根 `.runtime/` 不保存期次实例。
- 入口：[`skills/testing-layer-runtime/SKILL.md`](https://github.com/xinghang-ee-cs/dev-runtime-skill/blob/main/skills/testing-layer-runtime/SKILL.md)
- 不负责：默认重跑 long 已通过的自动化、修改业务代码或批准上线。

## ai-code-inspection

- 用途：按 10 种真实工作场景处理检查与诊断；在四 Skill 项目中为确认的实现缺陷创建 `bugfix-case/v1` 和 Bug Contract，再交给 Long。
- 入口：[`skills/ai-code-inspection/SKILL.md`](https://github.com/xinghang-ee-cs/dev-runtime-skill/blob/main/skills/ai-code-inspection/SKILL.md)
- 运行态：首次使用时从 Skill 模板初始化到项目根目录 `.runtime/ai-code-inspection/`。
- 不负责：上线发布、生产门禁、企业级安全验收、无准入的猜测修复或大规模重构。

:::caution[规则优先级]
教程与 Skill 源文件不一致时，以当前版本的 `SKILL.md` 和它路由的 references 为准，并修订教程。
:::
