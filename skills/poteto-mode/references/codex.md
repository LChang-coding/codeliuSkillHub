# 在 Codex 中使用上游工作流

这里统一说明 pstack 的工具名在本仓库里的含义。原剧本保留步骤、排查方法和验收依据。遇到特定客户端、模型和权限的描述时，用下面的做法。

| 资料中出现的名字 | 在本仓库怎么做 |
|---|---|
| Task、swarm、interrogate、arena、指定厂商模型、Cursor 规则 | 当前会话按顺序收集证据、尝试反例、比较候选方案。仅在用户明确要求且环境允许时才委派，交代范围和验收，复核返回结果。没有独立复核时不要冒称有 |
| control-ui、control-cli、/loop、todolist | 采用可用的界面工具、终端和任务记录。复现原始动作，设定停止条件。缺少真机时指出替代检查的局限 |
| /deslop、no-comments、comment-sicko | 读 [代码整洁](../../codeliu-clean-code/SKILL.md) 和 [注释审查](../../no-comments/SKILL.md)，清理错漏和无效重复，保留必要的中文说明 |
| technical-writing、unslop | 按 [文字审查](../../unslop/SKILL.md) 删套话。界面上的视觉与交互问题交给 [前端](../../codeliu-frontend/SKILL.md) |
| benchmark-checklist、show-me-your-work | 写下环境、输入、基线、单位、轮数与波动，同条件复测。列实际命令、结果和未覆盖范围 |
| PR、stack、watch-pr、Bun、自动批准、部署、清理工作树 | 日常任务到本地验收为止。涉及这些动作时，先确认任务范围、实际工具、账号与目标。沿用当前环境的安全约束，缺少工具时不自动安装或启动后台服务 |

## 22 个剧本

同一问题选最具体的一项。简单问答、命名建议或局部编辑可以直接使用专项规则。只在用户要求对应的操作时才走发布、自治或清理流程。

- 查故障时选 [调查](../playbooks/investigation.md)、[修复](../playbooks/bug-fix.md)、[性能](../playbooks/perf-issue.md)、[运行现场](../playbooks/runtime-forensics.md) 或 [追踪记录](../playbooks/trace-forensics.md)。
- 交付功能时选 [功能](../playbooks/feature.md)、[重构](../playbooks/refactoring.md)、[原型](../playbooks/prototype.md)、[视觉比对](../playbooks/visual-parity.md) 或 [分阶段计划](../playbooks/multi-phase-plan.md)。
- 沉淀经验时选 [编写技能](../playbooks/authoring-a-skill.md)、[评测](../playbooks/eval.md) 或 [逐轮改进](../playbooks/hillclimb.md)。
- 接续工作时选 [恢复会话](../playbooks/session-pickup.md)、[安全暂停](../playbooks/pause-safely.md)、[自主执行](../playbooks/autonomous-run.md)、[完整流程](../playbooks/autopilot-full.md) 或 [分支栈](../playbooks/autopilot-stack.md)。
- 协作交付时选 [开 PR](../playbooks/opening-a-pr.md)、[观察检查](../playbooks/babysit.md)、[发布](../playbooks/shipping.md) 或 [清理工作树](../playbooks/worktree-cleanup.md)。
