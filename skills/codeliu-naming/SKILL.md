---
name: codeliu-naming
description: 依据业务行为为目录、类、接口、方法、变量、状态、表字段、配置、组件和事件命名，审查含糊旧名及重命名的兼容范围。
---

# 项目命名

先写调用处，再给定义起名。按“业务对象、动作、完成条件、失败和副作用”检查，保留足以让调用者做对决定的最少信息。

1. 查现有词典、真实调用与相邻名字，同一概念优先沿用已有词。区分操作者、目标人和资源拥有者。接收者已说清对象时别重复。
2. 类型用对象和主要职责，方法用动词，布尔量像问句。时间点、持续时间、单位、集合和索引分别表达。`expiresAt`、`timeoutMs`、`agentsById` 传达不同约束。
3. 读操作区分 `find` 允许没有、`require` 缺失中止、`list` 多项。预览不能暗中提交，`tryClaim` 会竞争执行权。`requestCancellation` 表示发起，`markCancelled` 表示写业务终态，`awaitTermination` 才承诺等待。
4. “冻结、回放、租约”先找真实保证。保存版本号就写 `selectedVersion`，补发事件用 `streamEventsAfter`，有持有人、到期与接管条件才考虑 `Lease`。不要用名词发明机制。
5. 只因拼写偏好不改公开契约。核对序列化别名、SQL、YAML 步骤、反射、事件订阅与调用方。类型和注释都不能弥补同一方法承担互斥业务的歧义。

只问一个名字时给首选调用和适用条件，必要时给反例。批量审查列旧名、新名、证据、是否保留与兼容验证。审查不会自动授权改代码。

先查 [场景目录](references/index.md)，用锚点只取目标小节。A 为 [业务场景](references/business.md)，B 为 [工程符号](references/engineering.md)，C 为 [跨行业](references/industries.md)。[方法、类型、评审和词典](references/rules.md) 含 Java 约定和决策模板。共 43 组、300 例，示例名称按当前契约调整。
