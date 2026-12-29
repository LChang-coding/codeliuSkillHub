<a id="part-b"></a>
## B · 工程场景 · 从代码所在的位置找名字

<a id="scene-paths"></a>
### B01 · 包名、子目录与 Java 文件落点

**九层目录 · 按文件找**　只看最后两级目录和文件名，应该能说出“这是谁的事、进来找什么”。下面省略模块与公共包前缀，路径取自 `V1`.4 目标树。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 修改网页发给服务端的聊天字段 | `protocol/chat/v1/ChatRequestDTO.java` | 同目录的 `ChatResponseDTO.java` 管返回内容。按协议版本把输入输出放在一起，修改契约时能一起检查。 |
| 让触发器发起整次 `Agent` 装配与注册 | `service/api/agent/IAgentRegistrationService.java` | 流程内单个步骤的接口是 `IAgentAssemblyService`。把二者分开可以避免步骤重新发起整条流程。 |
| 实现固定装配流程要调用的具体步骤 | `service/impl/agent/assembly/AgentAssemblyService.java` | 调整步骤先后到 `flows/agent/assembly.yaml`。调整如何创建一个模型才进 `Java` 实现。 |
| 查为什么某次工具调用要求人工同意 | `service/impl/tool/approval/ToolApprovalService.java` | 沿调用全程排查去 `service/impl/tool/gateway/ToolGateway.java`。审批只占调用链中的一段。 |
| 修改检索工具能消耗多少额度 | `service/impl/rag/retrieval/RagToolBudget.java` | 额度按检索规则使用，放到 `retrieval` 旁边。名字里无需再重复 `ServiceImpl` 或 `CommonUtils`。 |
| 检查某次运行的可用状态 | `model/run/enums/RunStatus.java` | 跟踪一次运行本身用 `model/run/entity/ChatRunEntity.java`。状态词表和带身份的对象修改原因不同。 |
| 查运行记录的 `SQL` 映射 | `infrastructure/sql/run/po/ChatRunPO.java` | 组合查询和条件写入看 `infrastructure/sql/run/repository/ChatRunRepository.java`。表字段不必进入公开协议。 |
| 新增一种可复用线程池的标识 | `threadpool/PoolId.java` | 新增一种固定业务流程才看 `engine/FlowType.java`。一个流程可以使用多个池，多个流程也能共享一个池。 |

目标路径来自示例项目的 V1.4 规划。

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-model"></a>
### B02 · 数据对象、集合、布尔量与时间

**model · 变量和类型**　同样是一个编号、一张表或一个布尔值，最容易犯的错是没说清它在这次调用中代表谁。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 旧运行被用户新指令取代 | `previousRunId` / `successorRunId` | 只有亲子委派才用 `parentRunId` 和 `childRunId`。先后替换与并行委派决定两种不同的查询路径。 |
| 按编号快速查一个 `Agent` | `agentById` | 每个用户有多条会话时用 `sessionsByUserId`。前面的名词单复数提示取回一个对象还是一组对象。 |
| 先按租户，再按 `Agent` 查询 | `agentsByTenantId` | 若还要按两个维度精确命中一个对象，可用 `agentByTenantAndId`，配合明确的组合键类型。不要把拼接顺序藏在 `key1` 里。 |
| 按当前权限筛过的一组工具编号 | `allowedToolIds` | 用户勾选的是 `selectedToolIds`，最终实际调用的是 `invokedToolIds`。选过的工具不一定获授权。 |
| 区分正在执行、允许执行、按规则应当执行 | `isRunning` / `canRun` / `shouldRun` | 是否曾经执行过用 `hasRun`。问句不同，调用者用它控制按钮、校验权限或安排任务的方式也不同。 |
| 失败后还允许重试几次 | `remainingRetries` | 已经失败的次数用 `failureCount`。首次失败时剩余额度取决于策略，无法从一个 `count` 猜出来。 |
| 持有一次装配过程中间产物 | `AgentAssemblyContext` | 装配前的输入可用 `AgentAssemblySpec`，装配结束后的结果用 `AgentAssemblyResult`。避免把可变上下文直接返回给调用者。 |
| 查询一天的记录，次日零点不算在内 | `startInclusive` / `endExclusive` | 若数据库查询包含结束时刻，明确用 `endInclusive`。相邻两天的报表不能都算入同一条零点记录。 |

源码入口　`ChatRunRepository.bindSuccessor` L88 · `SessionRagSettingService.resolveRunSnapshot` L122

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-contract"></a>
### B03 · 对外协议、应用入口与接口错误

**protocol · trigger**　同一个“创建会话”从网页走进服务端，会换几次表达方式。只有信息或责任真的变了，才需要新类型。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 网页提交创建会话所需字段 | `CreateSessionRequestDTO` | 服务端补入可信租户和操作者后可以叫 `CreateSessionCommand`。字段和约束完全相同时，沿用一个合适的类型就够了。 |
| 向网页返回新会话的编号和标题 | `CreateSessionResponseDTO` | 列表每一行用 `SessionSummaryDTO`。列表没有返回完整详情，就不要让人误以为可直接当详情编辑。 |
| 控制器接收创建请求 | `SessionController.create(request)` | 在没有接收者提示的 `RPC` 中用 `CreateSession`。只写 `create` 时，调用者必须能在旁边看到创建的对象。 |
| 翻到下一页且不再返回上一页末条 | `afterMessageId` / `nextCursor` | 前者要求客户端知道消息编号，后者是服务端提供的翻页凭据。两者不应在协议中随意互换。 |
| 客户端只想修改会话标题 | `renameSession(sessionId, title)` | 允许按指定字段部分修改用 `patchSession`。只改标题的调用不应有覆盖其他设置的风险。 |
| 两人同时编辑，提交的版本已过期 | `SESSION_REVISION_CONFLICT` | 查不到该会话用 `SESSION_NOT_FOUND`。前者适合重新加载再合并，后者可能已被删除。 |
| 错误需要给机器和人分别读取 | `errorCode` / `message` / `traceId` | 机器依据稳定代码分支，人看可翻译的提示，排查时用链路号。不要让程序匹配中文提示。 |
| 兼容迁移前后的两种会话标识 | `legacySessionId` / `sessionId` | 只有同时接收两种标识才需要 `legacy`。若只是 `JSON` 字段改拼写，保留旧别名并映射到同一内部字段，避免业务代码维护两个值。 |

源码入口　`AgentServiceController.chatStream` L363 · `SessionDomain.createSession` L55

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-service"></a>
### B04 · 服务接口、实现、策略与组装器

**service · 接口与实现**　先画出真实调用，再挑类名。接口说能做什么，类名里的限定词解释为什么需要这种实现。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 触发器依赖工具执行能力 | `IToolInvocationService.invoke(request)` | 若职责只有查询工具定义，用 `IToolCatalogService`。两个接口分开，查询页面不必拥有执行能力。 |
| 已有唯一实现，项目按同名接口配对 | `ToolInvocationService` | 对接另一种后端时可用 `RemoteToolInvocationService`。只有读者需要区分的实现差异才值得放入类名。 |
| 按用户和工具规则决定是否需要审批 | `ToolApprovalPolicy` | 真正创建审批单、保存并发通知的是 `ToolApprovalService`。单测一条规则不该连上消息系统。 |
| 把运行材料拼成一次调用的参数 | `ToolRequestAssembler` | 若只在两个字段结构间转换，用 `ToolRequestConverter`。拼装多个来源与逐字段映射的改动原因不同。 |
| 根据名称挑一个已注册的工具 | `ToolResolver` | 按配置创建新客户端用 `ToolClientFactory`。选择已有对象时不应让调用者担心谁释放连接。 |
| 把审批条件抽到一个小方法 | `requiresApproval(invocation)` | 只有多个地方需要独立维护这套判断时才提取 `Policy`。能讲清楚一个条件，无需为了后缀增设文件。 |

源码入口　`ToolGateway.invoke` L195 · `ToolResolver.resolve` L58 · `AgentToolPermissionService.resolve` L35

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-engine"></a>
### B05 · YAML 屏障、装配与动态拓扑

**engine · service**　`YAML` 给固定步骤排顺序，`Service` 定义步骤做什么。画布临时决定的图及其分支留在工作流业务里。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 外部触发一条预先定义的装配流程 | `executionEngine.execute(FlowType.AGENT_ASSEMBLY, context)` | 如果只执行一个领域动作，直接调用 `service`。只有能找到对应流程定义，才新增 `FlowType`。 |
| 给固定流程起名 | `CHAT_PREPARE` / `AGENT_ASSEMBLY` | 前者止于聊天材料就绪，后者止于 `Agent` 装配完成。不要用 `CHAT_ALL` 把生成、推送和保存都暗示进去。 |
| 为装配的各个阶段取步骤名 | `prepareApi` → `prepareModel` → `assembleAgents` → `assembleWorkflows` → `assembleRunner` → `registerAgent` | 这些是服务方法，各自说明完成了什么。`step1` 只能表示位置，调整顺序后就会误导。 |
| 并行准备历史、附件和证据 | `loadHistory` / `loadAttachments` / `prepareEvidence` | 这些动作互不读取彼此结果时才可同批执行。不同方法各写自己的产物，别都叫 `prepareData`。 |
| 下一步需要前面整批结果 | `parallel` | 把可并发的步骤放进同一组，下一顶层步骤自然等待整组成功。只依赖某个节点的动态图交给工作流服务，不再加逐行等待开关。 |
| 屏障之后拼装模型输入 | `contextService.buildPrompt(context)` | 只决定何时放行的是引擎，知道如何拼提示词的是服务。业务动作不放进 `engine.buildPrompt`。 |
| 用户在画布上临时新增一条分支 | `workflowService.executeGraph(graph, context)` | 图作为业务参数传入。节点数量随用户操作变化，不需要为每种画布组合增加一个流程枚举。 |

方案依据见 [架构指南第 3、4 节](../../codeliu-architecture/SKILL.md)。以下按目标方案命名。

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-pool"></a>
### B06 · 线程池、并发限制与超时

**threadpool · 并发**　先问哪种任务会把谁堵住，再给池命名。池名应让排查者知道哪类工作正在排队。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 固定流程同一批的并发步骤 | `FLOW_PARALLEL` | 若负责运行用户画布的节点，用 `WORKFLOW_NODE`。都能并行并不代表它们应共享同一份容量。 |
| 安排就绪节点，等待并收集结果 | `WORKFLOW_COORDINATOR` | 真正执行节点用 `WORKFLOW_NODE`。若协调任务占满线程又同步等待同池节点，子任务可能排不上。 |
| 入库与清理任务需要分别限速 | `RAG_INGEST` / `RAG_DELETE` | 若容量和阻塞风险相同且无需隔离，可统一为 `RAG_MAINTENANCE`。名字本身不会实现资源隔离。 |
| 限制同时运行数和排队数 | `maxConcurrentTasks` / `queueCapacity` | 线程数用 `maxThreads`。一个异步任务可能不一直占用线程，三个上限不能互相代替。 |
| 排队最多等三秒 | `queueTimeoutMs` | 开始后最多跑三秒用 `executionTimeoutMs`。若包含排队和执行全过程，用 `totalTimeoutMs`。 |
| 提交被拒后统计次数 | `rejectedTaskCount` | 运行出错用 `failedTaskCount`。被拒任务根本没开始，调大重试次数未必能缓解拥堵。 |
| 停止接收新任务并等在途任务结束 | `shutdownAndAwaitTermination(timeout)` | 只发出关停信号用 `shutdown`。等待有上限时还要让调用者知道是否超时。 |

源码入口　`WorkflowExecutorConfig.workflowCoordinatorExecutor` L40 · `WorkflowExecutorConfig.workflowNodeExecutor` L52

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-sql"></a>
### B07 · 数据库、持久化对象与并发写入

**infrastructure · sql · model**　读一行、锁一行和改一行都可能用同一个主键，方法名要让人一眼看出代价。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 按运行号查一条记录，允许没找到 | `runs.findById(runId)` | 要求必须存在用 `requireRun`。查无结果可继续时，异常会让普通分支变得难读。 |
| 取会话中最近创建的运行 | `findLatestRunBySession(sessionId)` | 只找可以继续的运行用 `findResumableRun`。最近一次可能已经被取消。 |
| 事务中锁住本轮，准备写回 | `lockRunForUpdate(runId)` | 普通查询用 `findById`。锁应在调用点显眼，提醒读者注意事务范围和等待。 |
| 只有状态仍为预期值时才更新 | `tryTransition(runId, expectedStatus, nextStatus)` | 冲突会抛错时用 `transitionOrThrow`。若返回影响行数，调用者要处理零行更新。 |
| 新建行时拒绝重复编号 | `insertRun(row)` | 存在时覆盖指定列才用 `upsertRun`。普通 `save` 无法判断重复请求会不会改旧记录。 |
| 从运行表取完整一行 | `ChatRunPO` | 列表只取标题、状态时用 `RunSummary`。部分字段构成的查询结果不适合直接整行写回。 |
| 保存最后一次修改时间 | `updated_at` / `updatedAt` | 业务结束时间用 `finished_at`。补录说明也会更新记录，不能据此推断运行结束时间。 |

源码入口　`ChatRunRepository.query` L43 · `ChatRunRepository.lock` L49 · `ChatRunRepository.transition` L74

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-mq"></a>
### B08 · 消息投递、重复消费与失败恢复

**infrastructure · mq**　按消息经过的位置命名。业务写入成功、消息发出、对方处理完成，各有独立证据。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 请求后台压缩会话上下文 | `CompactContextCommand` | 压缩真正完成后发 `ContextCompacted`。命令可能遭拒，事件描述已发生的事实。 |
| 业务事务内登记待发送消息 | `appendOutboxEntry(event)` | 已向消息系统发送才用 `publish`。只写待发表不能告诉调用者下游已经收到。 |
| 多个发送者竞争一批待发表记录 | `tryClaimDueEntries(limit)` | 只查看候选用 `listDueEntries`。两个发送者能看到同一条记录，但只有一个应拿到处理权。 |
| 收到重复消息，判断业务动作是否已落地 | `wasEventProcessed(eventId)` | 仅看消息是否到达过用 `wasReceived`。前一次可能在收件后、写业务数据前崩溃。 |
| 确认单次投递无需再次发送 | `acknowledgeDelivery(deliveryTag)` | 业务完成另用 `markJobCompleted`。确认的是投递，未必是整个后台任务。 |
| 超过尝试次数转入失败队列 | `moveToDeadLetterQueue(message)` | 把修好的一批消息送回业务队列用 `requeueDeadLetters`。重新入队后业务仍可能失败。 |
| 第一次执行加两次重试 | `maxAttempts = 3` / `maxRetries = 2` | 两种约定选一种。把首次执行也算成重试会多调用一次外部服务。 |

源码入口　`RagOutboxClaimService.claim` L22 · `RagOutboxPublisher.publishDueBatch` L77 · `ContextCompactionConsumer.consume` L63

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-cache"></a>
### B09 · 缓存、失效与版本判断

**infrastructure · cache**　缓存里没有，不代表数据库里没有。读者最需要知道这次调用是否会访问下一级存储。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 只从内存尝试取运行状态 | `findCachedRunState(runId)` | 未命中就查数据库再填充用 `getOrLoadRunState`。一个热循环里的调用可能由此产生大量查询。 |
| 打开会话前预先加载最近消息 | `warmRecentMessages(sessionId)` | 用户打开时按需读用 `loadRecentMessages`。预热失败后通常仍应允许按需加载。 |
| 取消后立即让旧运行状态失效 | `invalidateRunState(runId)` | 同时取回新值并覆盖用 `refreshRunState`。失效之后可能暂时没有值。 |
| 移除已压缩的第 120 条及之前的消息 | `removeMessagesThrough(120)` | 只移除第 120 条以前的用 `removeMessagesBefore(120)`。包含边界与否决定摘要是否重复一条消息。 |
| 缓存有效时长与过期时间点 | `ttlSeconds` / `expiresAt` | 若根据版本立即作废，用 `cachedRevision` 和 `currentRevision`。没到时间也可能已经过时。 |
| 清空某个会话关联的缓存 | `evictSession(sessionId)` | 删除持久会话用 `deleteSession`。用户退出页面时不应连聊天记录一起清掉。 |

**对照源码**　`removeRecentMessagesThrough` 用已覆盖的序号作为清理上界。摘要覆盖到第 120 条时，名称里的 `Through` 提醒维护者，第 120 条也在清理范围内。

源码入口　`RunStateSnapshotCache.invalidate` L173 · `ContextCacheRepository.warmRecentMessages` L128 · `ContextCacheRepository.removeRecentMessagesThrough` L142

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-network"></a>
### B10 · 远端调用、超时与结果未知

**infrastructure · http · rpc**　请求发出、收到响应、业务生效是三件事。对方有没有执行过，决定下一步该查还是重发。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 向第三方检索服务发出一次查询 | `searchClient.search(request)` | 负责合并多个来源并去重的用 `searchService.search`。调用者能据此区分远端原始结果与业务结果。 |
| 提供不依赖供应商的存储能力 | `ObjectStoragePort` | 接入某个具体存储服务用 `MinioObjectStorageAdapter`。换供应商时业务端的名字仍然成立。 |
| 连接建立与读响应分别限时 | `connectTimeoutMs` / `readTimeoutMs` | 全程共用的上限叫 `requestDeadline` 或 `totalTimeoutMs`。前者用截止时刻，后者用时长。 |
| 提交远端任务后连接中断，尚不知对方是否接单 | `SUBMISSION_UNKNOWN` | 对方明确拒绝才是 `REJECTED`。先根据请求号查已有结果，避免把“没收到回复”写成“没有发生”。 |
| 重复发送同一次业务请求 | `idempotencyKey` / `attemptId` | 同一业务动作复用前者，每次网络尝试更换后者。否则既无法去重也很难排查重试。 |
| 获取已存在任务的最新状态 | `fetchTaskStatus(taskId)` | 循环查询到结束用 `pollUntilFinished`。两种方法可能相差数十次远程调用。 |

源码入口　`RagBenchmarkHttpClient.getTask` L114 · `RagBenchmarkHttpClient.retryTask` L120 · `McpProtocolClientSupport.callTool` L89

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-local"></a>
### B11 · 本地文件、CLI 与子进程

**local · os**　命令文本、进程句柄和进程结果代表三个阶段。启动成功并不能证明命令执行成功。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 定位系统中可执行的程序 | `findExecutable(commandName)` | 只检查给定路径用 `isExecutableFile(path)`。一个需要搜索环境，另一个只判断一个文件。 |
| 整理程序名、参数和工作目录 | `ProcessSpec(executable, arguments, workingDirectory)` | 正在运行的实例叫 `runningProcess`。配置里不应出现“已经退出”这类运行态字段。 |
| 启动常驻工具进程并立即返回 | `startProcess(spec)` | 等到程序退出才给结果用 `runToCompletion`。调用者要知道会不会一直等待。 |
| 解析命令执行的结果 | `exitCode` / `stdout` / `stderr` | 仅仅读到标准错误流不能一律判失败。是否成功取决于命令约定和退出码。 |
| 给进程一个自行退出的机会 | `requestTermination(process)` | 超过时限强制终止用 `forceTerminate`。需要等退出确认时再调用 `awaitExit`。 |
| 清理本次解压产生的临时目录 | `deleteExtractionDirectory(tempDir)` | 保留原始包，只删除临时副本。含混的 `cleanup(path)` 很难看出允许删除到哪一级。 |

源码入口　`Application.isExecutableFile` L136 · `StdioMcpTransportClientFactory.create` L88 · `RagBenchmarkCli.main` L26

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-bootstrap"></a>
### B12 · 启动、配置、钩子与关闭

**bootstrap · config**　把“什么时机触发”留给启动层，把“实际做哪件事”放在能被命令、测试或其他入口重复调用的服务里。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 提供应用启动入口 | `Application.main(args)` | 可独立运行的评测命令用 `RagBenchmarkCli.main`。两个入口面向不同操作者，避免都叫 `Main`。 |
| 集中接收运行开关和数值 | `WorkflowExecutorProperties` | 根据数值创建线程池等组件用 `WorkflowExecutorConfig`。区分“配置值不对”和“创建方式不对”。 |
| 应用就绪后触发预装 | `onApplicationReady(event)` | 若实现框架规定的 `onApplicationEvent` 就保留签名。把具体预装工作交给 `preloadAgents`，不额外包一层同义方法。 |
| 控制是否在启动时预热 | `preloadAgentsOnStartup` | 预热是否已完成用 `agentsPreloaded`。开关为真时启动过程仍可能失败。 |
| 读取配置时没有填写并发数 | `defaultConcurrency` | 系统允许的最大值用 `maxConcurrency`。默认四个不代表用户不能配置八个。 |
| 应用退出时不再接收新工作 | `stopAcceptingTasks()` | 等待尚未完成的工作收尾用 `awaitInFlightTasks`。先停止接单，再等待现有任务退出。 |

源码入口　`Application.main` L33 · `AiAgentAutoConfig.onApplicationEvent` L23 · `WorkflowExecutorConfig.workflowNodeExecutor` L52

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-web"></a>
### B13 · 工作台页面、组件、状态与事件

**web · 交互**　页面名沿用用户认得的业务词。按钮发出意图，组件拿到确认结果后才改变最终状态。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 打开一整页聊天工作台 | `ChatWorkspaceView.vue` | 只展示消息的区域用 `MessageList.vue`，输入区域用 `ChatComposer.vue`。页面负责协调会话，子组件只管各自的交互。 |
| 工作流编辑器调用后端保存草稿 | `workflow.api.ts` → `saveDraft` | 多个组件共享未保存内容时用 `workflow.store.ts`。请求逻辑与界面编辑状态变化的原因不同。 |
| 复用聊天增量接收和取消订阅 | `useChatStream.ts` | 主动请求停止后端运行用 `useRunCancellation.ts`。离开页面卸载订阅不应误触发取消。 |
| 用户点了取消按钮 | `emit('cancel-requested', runId)` | 后端确认停止后再发 `cancelled`。监听者可能据此关闭进度提示，不能提前宣布成功。 |
| 区分可点击和正在提交 | `canCancel` / `isCancelling` | 禁止点击用 `!canCancel`，别写 `!isCancelDisabled`。正在请求时与本来没有权限时应有不同提示。 |
| 工作台选中某条会话但尚未加载 | `selectedSessionId` / `loadedSessionId` | 两个值不同说明还在切换。旧请求迟到时不能把内容画到新会话下面。 |
| 后端查不到数据与尚未加载 | `EMPTY` / `LOADING` / `FAILED` | 空数组无法同时说明加载状态和请求结果。只有请求成功且零条记录才展示空页面。 |
| 一行展示父子任务的进度 | `OrchestrationRunCard.vue` | 整页统计可用 `DashboardView.vue`。组件名前半段说展示什么，后半段说在页面中承担什么角色。 |
| 输入框里还有没提交的内容 | `draftText` / `submittedText` | 服务器回显的是 `savedText`。请求未完成时用户可能已继续输入，用返回值覆盖草稿会丢掉新文字。 |

文件名参考示例项目的 V1.4 工作台目录，交互事件和状态名为建议写法。

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-tests"></a>
### B14 · 单元测试、集成测试与评测

**test · benchmark**　测试失败时，名字要能直接回答哪条业务承诺被破坏。不要让人先翻两百行准备数据。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 取消后本机不能再读到旧状态 | `shouldInvalidateImmediatelyAfterLocalCancellation` | 只写 `testCancel` 看不出在测缓存还是运行状态。触发条件和预期行为都要在名字里。 |
| 永久性业务错误不再重试 | `shouldNotRetryPermanentBusinessFailure` | 短暂网络故障另测 `shouldRetryTransientFailure`。把两者放一起会掩盖误重试。 |
| 准备一个正在等待工具审批的运行 | `aRunAwaitingToolApproval()` | 随机创建通用对象才用 `randomRun`。测试依赖的前置状态值得在调用处直接说明。 |
| 用真实子进程验证标准输入输出通信 | `McpStdioIntegrationTest` | 只测试请求字段转换用 `McpRequestConverterTest`。看到名字就能预期是否需要外部环境。 |
| 单条检索样本的期望与实际引用 | `expectedCitationIds` / `actualCitationIds` | 模型找到的候选叫 `retrievedChunkIds`。进入候选集合不代表最终被引用。 |
| 评估命中质量与压测并发性能 | `RagBenchmarkRunner` / `RagLoadBenchmarkRunner` | 前者看能否找到证据，后者看负载上升时延迟和失败率如何变化。两种结果不能共用一个 `score`。 |
| 统计最慢一批请求的响应时间 | `p95LatencyMs` | 平均值用 `meanLatencyMs`。统计时还要标明样本窗口与是否纳入失败请求，避免跨报表错误比较。 |

源码入口　`RunStateSnapshotCacheTest.shouldReloadAfterTtlExpires` L47 · `RagBenchmarkHttpClientTest.shouldNotRetryPermanentBusinessFailure` L151 · `RagBenchmarkRunner.evaluate` L128

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-guarantees"></a>
### B15 · 冻结、回放、租约与重复执行

**model · 一致性**　这些词都暗含承诺。先找出谁在什么时候检查了什么。找不到执行依据，就把名字收窄到眼前做过的动作。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 本次只记住选定的工作流版本 | `selectedWorkflowVersion` | 若后续所有读取都使用固定版本才考虑 `pinnedVersion`。保存编号并不能阻止其他代码读取最新配置。 |
| 让调用方不能通过这个集合修改证据 | `readOnlyEvidence` | 元素也不可变且不受原集合后续更新影响，才有依据称 `immutableEvidence`。只读视图仍可能变化。 |
| 把断线期间的旧事件再次推到浏览器 | `streamEventsAfter(sequence)` | 从历史事件逐条恢复业务状态用 `rebuildStateFromEvents`。只补显示内容时，叫 `replayRun` 可能导致重复执行。 |
| 同一个调用号再次到达，直接取上次答案 | `resultForDuplicateCall(callId)` | 只有重做业务动作才用 `retryCall`。重复开票与找回上次发票是两种后果。 |
| 处理权给某个工作进程，过期后别人可接管 | `TaskLease(ownerId, expiresAt)` | 如果仅在日志记录谁处理过，叫 `lastWorkerId`。没有过期和接管判断就无需引入租约。 |
| 延长当前持有人的处理权 | `renewLease(ownerId, attemptId)` | 只报活用 `recordHeartbeat`。若旧持有人已经失去处理权，报活不能让它重新获得权利。 |
| 旧工作进程迟到，只有当前尝试能提交结果 | `completeIfCurrentAttempt(jobId, attemptId)` | 只读取当前持有人用 `findCurrentOwner`。只有写入时实际检查尝试编号，名字才能承诺拒绝过期结果。 |

**对照源码**　`RagLease` 确实保存 `owner` 和 `expiresAt`。`expiredAt(now)` 在时间恰好相等时也返回真。只靠这个判断仍不能证明旧执行者有权写回，还要看写入条件。

源码入口　`RagLease.expiredAt` L31 · `ToolGateway.duplicateResult` L325 · `RagIngestWorker.startHeartbeat` L1167

[返回场景索引](index.md#catalog) · [按词查](index.md#words)
