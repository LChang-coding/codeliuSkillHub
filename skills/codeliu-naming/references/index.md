# 通用项目命名指南

> 第 2 版 · 2026-12-28 · 43 个分组 · 300 个场景
> 配套阅读　[通用项目架构划分指南](../../codeliu-architecture/SKILL.md) · [代码整洁](../../codeliu-clean-code/SKILL.md)

**先找业务动作，再看它做到哪一步。** 选中一行后，读完最后一列。如果右边的条件才符合你的业务，就换成右边的名字。

比如产品说“把附件删掉”。先问一句，**用户明天还能从哪里找回它？**

| 用户希望发生什么 | 首选调用 | 调用后还保留什么 |
|---|---|---|
| 从这条消息上移走 | `unlinkAttachment(messageId, assetId)` | 原件仍在，其他消息仍可使用 |
| 放进回收站 | `moveToTrash(assetId)` | 文件仍在，用户可恢复 |
| 让别人打不开分享链接 | `revokeShare(shareId)` | 原件和别人已下载的副本仍在 |
| 清理存储桶里的指定对象 | `deleteObject(objectKey)` | 对象存储的版本、备份和保留策略另行核对 |

如果一个 `delete` 允许调用者把这四件事搞混，先把它的作用范围写出来。若团队已经统一约定 `attachments.unlink` 只解除关联，就沿用这个短名字。

[场景索引](#catalog) · [按常用词查](#words) · [按代码类型查](#symbols) · [起名步骤与模板](rules.md#steps)

<a id="catalog"></a>
## 场景索引

**A** 按本项目 14 个 Service 业务簇展开，知识库、工具、工作流再按实际动作细分。**B** 按九层架构及前端、测试等工程位置查。**C** 是其他行业的应用示例，可直接用于新项目。

标有“源码入口”的方法可在 Agent 项目 `bd2f352` 中定位，行号指向方法声明附近。**表格中间列均为该条件下的建议写法**，包含现有用词、目标方案和场景推演。一个场景不要求增加一个类，也不表示仓库已实现表中每项能力。

**[A · 业务场景 · 从用户的动作找名字](business.md#part-a)**　18 组 · 134 例

[A01 账号、登录与租户](business.md#scene-auth)　·　[A02 Agent 配置、装配与注册](business.md#scene-agent)　·　[A03 会话、消息与历史记录](business.md#scene-session)

[A04 聊天、流式回复与断开连接](business.md#scene-chat)　·　[A05 运行、取消、干预与重试](business.md#scene-run)　·　[A06 上下文、长期记忆与压缩](business.md#scene-context)

[A07 附件、原件与对象存储](business.md#scene-asset)　·　[A08 分享、预览、导入与撤销](business.md#scene-share)　·　[A09 知识库、上传与删除任务](business.md#scene-rag-admin)

[A10 文档解析、分块、向量化与索引切换](business.md#scene-rag-ingest)　·　[A11 检索范围、证据、配额与引用](business.md#scene-rag-query)　·　[A12 工具目录、权限、审批与调用网关](business.md#scene-tool)

[A13 技能包、版本发布与 MCP 接入](business.md#scene-skills)　·　[A14 画布、草稿、发布与图编译](business.md#scene-workflow)　·　[A15 工作流执行、分支与断线补读](business.md#scene-routing)

[A16 多 Agent 委派、等待与汇总](business.md#scene-orchestration)　·　[A17 定时计划、手动触发与执行记录](business.md#scene-schedule)　·　[A18 模型用量、成本与可观测性](business.md#scene-usage)

**[B · 工程场景 · 从代码所在的位置找名字](engineering.md#part-b)**　15 组 · 105 例

[B01 包名、子目录与 Java 文件落点](engineering.md#scene-paths)　·　[B02 数据对象、集合、布尔量与时间](engineering.md#scene-model)　·　[B03 对外协议、应用入口与接口错误](engineering.md#scene-contract)

[B04 服务接口、实现、策略与组装器](engineering.md#scene-service)　·　[B05 YAML 屏障、装配与动态拓扑](engineering.md#scene-engine)　·　[B06 线程池、并发限制与超时](engineering.md#scene-pool)

[B07 数据库、持久化对象与并发写入](engineering.md#scene-sql)　·　[B08 消息投递、重复消费与失败恢复](engineering.md#scene-mq)　·　[B09 缓存、失效与版本判断](engineering.md#scene-cache)

[B10 远端调用、超时与结果未知](engineering.md#scene-network)　·　[B11 本地文件、CLI 与子进程](engineering.md#scene-local)　·　[B12 启动、配置、钩子与关闭](engineering.md#scene-bootstrap)

[B13 工作台页面、组件、状态与事件](engineering.md#scene-web)　·　[B14 单元测试、集成测试与评测](engineering.md#scene-tests)　·　[B15 冻结、回放、租约与重复执行](engineering.md#scene-guarantees)

**[C · 跨行业场景 · 把同一套判断带到下一个项目](industries.md#part-c)**　10 组 · 61 例

[C01 购物车、报价、下单与关单](industries.md#scene-order)　·　[C02 支付、扣款、退款与对账](industries.md#scene-payment)　·　[C03 库存、发货、签收与退货](industries.md#scene-inventory)

[C04 优惠券、活动资格与积分](industries.md#scene-coupon)　·　[C05 订阅、续费、试用与访问权](industries.md#scene-subscription)　·　[C06 请假、审批、转交与抄送](industries.md#scene-approval)

[C07 预约、占位、候补与时区](industries.md#scene-booking)　·　[C08 站内信、短信、邮件与推送](industries.md#scene-notification)　·　[C09 批量导入、导出与报表](industries.md#scene-import)

[C10 内容编辑、审核、发布与下架](industries.md#scene-content)

<a id="words"></a>
## 拿不准一个常用词时

| 需求里的词 | 决定名字的那个问题 | 按条件选择 |
|---|---|---|
| 查一下 | 没找到能继续吗？读取会占用资源吗？ | [允许没有用 `find`，缺失就中止用 `require`，要锁行用 `lockForUpdate`](engineering.md#scene-sql) |
| 保存 | 保存后谁能看到变化？ | [草稿用 `saveDraft`，对新调用生效用 `publishWorkflow`](business.md#scene-workflow) |
| 处理 | 到底交出去什么产物？ | [解析文档用 `parseDocument`，计算向量用 `embedChunks`，写索引用 `upsertVectors`](business.md#scene-rag-ingest) |
| 校验 | 只回答是否允许，还是要占用一次执行权？ | [检查能力用 `canExecute`，取得授权用 `claimDispatchAuthorization`](business.md#scene-tool) |
| 取消 | 断开网页、请求停止，还是已停止？ | [解除订阅](business.md#scene-chat) · [请求、清理与最终状态](business.md#scene-run) · [关闭下次续费](industries.md#scene-subscription) |
| 删除 | 移除关系、撤权、清缓存，还是移除原件？ | [附件解绑](business.md#scene-asset) · [分享撤销](business.md#scene-share) · [缓存驱逐](engineering.md#scene-cache) · [整库异步清理](business.md#scene-rag-admin) |
| 完成 | 受理、提交、对方收到、最终成功，哪一步有证据？ | [任务触发](business.md#scene-schedule) · [渠道回执](industries.md#scene-notification) · [退款进度](industries.md#scene-payment) |
| 重试 | 是否确实要再做一次？ | [按进度恢复](business.md#scene-rag-ingest) · [查上次结果](engineering.md#scene-guarantees) · [结果未知](engineering.md#scene-network) · [重发消息](engineering.md#scene-mq) |
| 冻结 | 固定一次输入，限制读写，还是锁定稀缺资源？ | [固定版本和只读视图](engineering.md#scene-guarantees) · [预占库存](industries.md#scene-inventory) · [预约留位](industries.md#scene-booking) |
| 回放 | 补发、重建还是重新执行？ | [浏览器补读](business.md#scene-routing) · [重建状态](engineering.md#scene-guarantees) · [重跑任务](business.md#scene-run) |
| 租约 | 谁有权写，到期后别人能接管吗？ | [检查持有人与到期条件](engineering.md#scene-guarantees) · [只有心跳的情况](business.md#scene-rag-ingest) |

<a id="symbols"></a>
## 已经知道要给哪种代码起名

| 正在命名 | 先看实例 | 再查规则 |
|---|---|---|
| 目录、Java 文件、服务接口或实现 | [路径与文件](engineering.md#scene-paths) · [服务职责](engineering.md#scene-service) | [类型与后缀](rules.md#types) |
| 方法、参数、返回值、错误码 | [公开接口](engineering.md#scene-contract) · [远端请求](engineering.md#scene-network) | [动词及参数歧义](rules.md#verbs) |
| DTO、PO、枚举、布尔量、集合 | [数据对象](engineering.md#scene-model) · [数据库](engineering.md#scene-sql) · [运行状态](business.md#scene-run) | [变量和数据](rules.md#values) |
| YAML 步骤、线程池、配置项 | [执行引擎](engineering.md#scene-engine) · [线程池](engineering.md#scene-pool) · [启动层](engineering.md#scene-bootstrap) | [完整架构](../../codeliu-architecture/SKILL.md) |
| 页面、事件、测试、统计字段 | [工作台](engineering.md#scene-web) · [消息](engineering.md#scene-mq) · [测试](engineering.md#scene-tests) · [用量](business.md#scene-usage) | [评审清单](rules.md#review) |

[六步起名](rules.md#steps) · [动词速查](rules.md#verbs) · [类与目录](rules.md#types) · [变量与数据](rules.md#values) · [跨层示例](rules.md#example) · [旧名与新名](rules.md#cases) · [改名与验收](rules.md#review) · [新项目模板](rules.md#template)
