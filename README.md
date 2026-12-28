# codeliuSkillHub

个人精选与归档的 Agent Skills 仓库，当前收录来自 Lauren Tan (`@poteto`) [`pstack`](https://github.com/cursor/plugins/tree/main/harness/pstack/claude-code) 的核心工作流与工程规范 Skill。

## 已收录的核心 Skill（13 个）

### 1. 总控入口
- **`poteto-mode`**：`pstack` 总路由器（内含 `playbooks/`、`references/`、`scripts/`），根据任务类型自动匹配剧本并调度子流程与验证闭环。

### 2. 去 AI 味 & 代码洁癖
- **`unslop`**：清理文本、文档与界面文案中的“AI 废话”和空洞修饰。
- **`no-comments`**：在提交/Review 前清理多余注释，只保留真正解释 *why* 的上下文。

### 3. 动手前对齐 & 审视需求
- **`in-your-own-words`**：只读不改，强制先用大白话复述目标与边界再动代码。
- **`sharpen`**：在不扩大范围的前提下，补充专家视角、边界条件与验收方法。
- **`reframe`**：将口语化/模糊需求重构为准确的工程术语与概念模型。

### 4. 读懂旧代码 & 设计边界
- **`how`**：跨文件追踪功能的真实执行链路。
- **`why`**：结合 Git 历史解释代码“当年为什么这么写”。
- **`architect`**：先定类型、接口与模块边界，再写实现。

### 5. 强制验证 & 多方案 PK
- **`create-verification-skill`**：为当前仓库生成可执行的本地验证脚本，拿运行结果验收。
- **`tdd`**：测试驱动开发闭环。
- **`arena`**：并行跑多个实现方案并横向对比。
- **`figure-it-out`**：复杂迁移与疑难问题排查。

## 配套依赖（已一并收录）
- **`skills/principle-*`**（24 个原则叶子 Skill）：`poteto-mode` 及各剧本直接引用的核心工程原则。
- **`agents/`**：`poteto-agent.md`、`comment-sicko.md`。

## 来源致谢
- 上游项目：[cursor/plugins — `harness/pstack/claude-code`](https://github.com/cursor/plugins/tree/main/harness/pstack/claude-code)（作者 Lauren Tan / `@poteto`），遵循原仓库 `LICENSE`。
