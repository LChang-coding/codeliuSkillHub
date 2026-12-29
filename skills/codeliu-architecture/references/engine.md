## 3. YAML 屏障式执行

### 3.1 先决定这件事归谁

**Engine 管固定的先后和等待，Service 管业务决定与结果。** 判断时先问一句，“如果从 YAML 中删掉某一步，系统会不会允许一件本来禁止的事？”如果会，就把这条约束放回真正执行操作的 Service，确保从其他入口调用也绕不过去。

| 遇到的需求 | 建议入口 | 判断依据 |
|---|---|---|
| 查询用户、查会话、改昵称 | Trigger 直接调 Service | 一次能力调用已经能完成目标 |
| 收集报表所需的三份独立数据，再汇总 | YAML，三项同批，汇总在下一批 | 启动前就能确定步骤和等待关系 |
| 装配模型客户端、普通 Agent、组合 Agent 和 Runner | YAML 排大步骤，Service 处理组合 | 固定的是装配阶段，变化的是配置中的类型与数量 |
| 清洗文档、切块、建立候选索引 | 固定阶段可用 YAML | 是否启用新索引、如何从故障点继续，由 Service 决定 |
| 选择走哪条路、是否提前返回、循环几次 | Service | 下一步取决于运行中的数据 |
| 用户在画布上定义的 DAG、主子 Agent 协作 | Service 中的专用执行逻辑 | 每次传入的图、并行依赖、回调和恢复条件都可能不同 |
| 工具授权、幂等领取、失败审计、订单扣款 | Service 提供完整操作 | 调整配置不能跳过检查，或者让同一副作用发生两次 |

流程长短不是判断依据。一个包含十个步骤的工具调用可以是一个完整的 Service 操作。三个彼此独立的查询加一次汇总，就已经值得使用屏障。

### 3.2 用 YAML 写出一眼能看懂的顺序

本指南统一采用 **顶层顺序列表 + 显式 parallel 分组**。每个顶层元素就是一个批次，两个批次之间天然有一道屏障。省去逐行填写 `barrier: true/false`，也避免把“等待上一批”误读成“只等上一行”。

例如 `flows/chat/prepare.yaml` 只负责准备模型输入。假定资料检索只依赖已确定的问题和授权范围。

```yaml
flow: CHAT_PREPARE
steps:
  # 第 1 批，确定当前用户、会话和本次可用的资料范围
  - chatService.prepareRequest

  # 第 2 批，三项都只读取第一批的结果，分别写入不同字段
  - parallel:
      - memoryService.loadHistory
      - assetService.loadAttachments
      - ragService.prepareEvidence

  # 第 3 批，前面三项全部成功后才能开始
  - contextService.buildPrompt
```

```mermaid
flowchart LR
    A["准备请求"] --> B["读历史"]
    A --> C["读附件"]
    A --> D["取检索证据"]
    B --> E["屏障：全部成功"]
    C --> E
    D --> E
    E --> F["组装模型输入"]
```

假设历史用时 20 毫秒，附件用时 80 毫秒，检索用时 50 毫秒。三项同时开始且都成功时，组装步骤最早也要等到第 80 毫秒。**如果检索问题要根据历史记录改写，就把检索移到下一批。** 屏障只能保证等待，无法纠正错误的数据依赖。

| 批次 | 读什么 | 谁负责写什么 |
|---|---|---|
| 1 | 可信身份和请求 | prepareRequest 写入会话、问题和已授权范围 |
| 2 | 第一批的只读结果 | 三个方法分别写 history、attachments、evidence，互不修改 |
| 3 | 第二批全部结果 | buildPrompt 统一分配长度预算，写入 modelInput |

未启用自动检索时，`prepareEvidence` 根据已生效的业务配置写入空结果，不发起检索。是否允许读取某项资料仍由对应 Service 核查。并行方法不能依赖同批其他方法先完成，不能共同修改同一个普通集合，也不能抢写同一份剩余预算。

### 3.3 怎么定义、注册和调用

**定义。** 在项目枚举 `FlowType` 中新增 `CHAT_PREPARE`，在 Model 中定义 `ChatContext`。在已有服务接口上提供普通的同步方法，例如 `void loadHistory(ChatContext context)`。方法正常返回代表这一步真正完成，无法完成时抛出异常。不得只写一个失败标志后正常返回，除非这个结果已经由业务明确认定为可继续的降级结果。

**注册。** Bootstrap 在服务装配完成后加载受版本管理的配置。以下是装配关系示意，方法名用来解释设计，尚未实现通用引擎库。

```java
// 绑定枚举、上下文类型和配置文件，让引擎知道本流程能接收什么数据
loader.register(FlowType.CHAT_PREPARE, ChatContext.class, "flows/chat/prepare.yaml");

// 只将本流程允许使用的函数交给解析器，方法引用指向已经装配好的服务
resolver.allow(FlowType.CHAT_PREPARE, "chatService.prepareRequest", chatService::prepareRequest);
resolver.allow(FlowType.CHAT_PREPARE, "memoryService.loadHistory", memoryService::loadHistory);
resolver.allow(FlowType.CHAT_PREPARE, "assetService.loadAttachments", assetService::loadAttachments);
resolver.allow(FlowType.CHAT_PREPARE, "ragService.prepareEvidence", ragService::prepareEvidence);
resolver.allow(FlowType.CHAT_PREPARE, "contextService.buildPrompt", contextService::buildPrompt);

// 启动时一次性检查所有配置、绑定方法并生成只读的批次列表
ExecutionEngine executionEngine = loader.build(resolver);
```

也可以从明确标记的 Service 接口自动收集方法。手动绑定和自动收集择一使用。YAML 中的名称是已授权方法的别名，不允许根据字符串任意查找容器对象或执行表达式。使用 Spring 时绑定注入的代理对象，保留事务和拦截器行为。

**启动检查。** 流程编号必须与注册枚举一致，启用的编号不能遗漏或重复。拒绝空步骤、空并行组、歧义重载、未知方法、参数类型不匹配、嵌套并行和未知字段。报错时给出配置文件、批次、步骤名和原因。检查失败不发布半成品计划。

**调用。** 由入口选择枚举，每次新建上下文。网页、模型和用户上传的画布不能直接指定内部方法名或替换调度 YAML。

```java
// 从服务端确认的身份和本次请求构造独立上下文
ChatContext context = new ChatContext(currentUser, request);

// 读取已经绑定好的计划，逐批调用服务方法
executionEngine.execute(FlowType.CHAT_PREPARE, context);

// 同步执行成功后，读取最后一批产出的模型输入
ModelInput input = context.getModelInput();
```

**新增一个流程时**，先找现有 Service 能力，补齐缺少的方法和上下文字段，再写 YAML、增加枚举、注册并验证。不用为流程新建 Java 执行类，也不用给每个方法包一层节点类。

### 3.4 一次 execute 到底做什么

```text
启动时  YAML → 校验枚举、上下文和方法 → 缓存只读批次表
调用时  枚举 + 本次上下文 → 查表 → 核对类型 → 从第一批开始
单方法  当前线程执行，正常返回才能前进
并行组  向启动层注入的有界执行器提交任务，收集本次调用自己的完成结果
屏障处  全部成功 → 下一批。存在失败 → 不启动后续批次，报告原始失败
结束时  最后一批完成才返回，调用者从上下文取结果
```

缓存的是方法与顺序。任务句柄、异常、计时和可变数据都属于本次调用。多线程执行前显式传递可信身份和追踪信息，结束后释放线程上的临时状态。不要假设子线程会继承调用线程的数据库事务。

- **失败。** 同批一个步骤失败，停止推进，尝试取消尚未开始的任务，等待已启动任务结束或确认停止。保留步骤名和原始异常，避免清理错误覆盖它。提交途中线程池拒绝任务也走这条路径。
- **超时与取消。** 发出取消信号不代表任务已经停止。未确认停止时隔离本次上下文，禁止继续使用其结果。外部写入前由 Service 再核对执行权。屏障不提供事务回滚，也不自动重试整批。
- **异步边界。** 方法如果只投递了一条消息，返回只说明投递动作已完成。后台工作完成与否，由任务记录、消费回调和恢复服务判断。SSE 建立连接也不等于回答生成完毕。
- **能力上限。** 若 C 只需等 A，无需等较慢的 B，屏障会多等 B。只有当这种额外等待确实不可接受时，才在业务 Service 中引入更细的依赖调度。

### 3.5 代码依赖与运行入口

| 模块 | 可以直接引用的内部能力 |
|---|---|
| `protocol`、`model` | 各自独立，不依赖引擎和具体技术实现 |
| `service/api`、`service/port` | 业务数据类型 |
| `service/impl` | 业务接口、外部能力接口和业务数据类型 |
| `engine/core` | 通用枚举、方法调用与并发机制，不认识 Agent、订单或某个具体 Service |
| `trigger` | 协议、业务数据、Service 接口，以及执行器入口和项目枚举 |
| `local`、`infrastructure` | 业务所需的接口和数据类型，技术回调可依赖相应的业务入口接口 |
| `threadpool` | 核心仅使用 JDK 并发能力，上下文传递可读取 Model 中的必要标识。禁止依赖具体 Service、Engine 和 Bootstrap |
| `bootstrap` | 负责把以上组件连起来，其他模块不反向引用它 |

同一个 Service 方法既能由普通代码调用，也能在允许的 YAML 中被调度。Service 不查询全局引擎、不读取流程文件，也不负责寻找下一步。若业务内部需要复用一整条已注册流程，通过业务侧的小接口连接到装配层提供的适配实现。注册表只绑定实际步骤，不能再把该入口本身注册为自己的步骤。

## 4. 两个源码案例：为什么一个适合拆，另一个要保留

以下根据 LCodeWorkflowAgent 主仓库 `bd2f352` 的现有代码说明。左侧类名是现状，新的 YAML、方法名和目录是重构建议。可按类名和方法名在原仓库搜索。

### 4.1 Agent 责任树装配：把固定顺序提出来

现有 `ArmoryService.acceptArmoryAgents` 遍历配置表，为每张表创建独立的 `DynamicContext`，从根节点开始装配。大部分节点的下一步是固定的。需要根据配置反复选择类型的地方集中在 `AgentWorkflowNode`。

| 现有代码 | 改造后放在哪里 | 需要保留的行为 |
|---|---|---|
| RootNode | 由引擎进入第一批 | 每张配置表使用独立上下文 |
| AiApiNode → ChatModelNode | prepareApi → prepareModel | 客户端依赖前一步创建的 API 通道 |
| AgentNode | assembleAgents | 建立普通 Agent，保留各自的模型覆盖和工具设置 |
| AgentWorkflowNode 与三个分支 | assembleWorkflows 内部 | 按配置顺序循环，按类型构建组合 Agent |
| RunnerNode | assembleRunner → registerAgent | 选定根 Agent，挂载插件，完成后按 agentId 注册 |

推荐将装配顺序写入 `flows/agent/assembly.yaml`。这里每一步都要使用上一步的产物，六个单方法批次最容易核对。

```yaml
flow: AGENT_ASSEMBLY
steps:
  - agentAssemblyService.prepareApi
  - agentAssemblyService.prepareModel
  - agentAssemblyService.assembleAgents
  - agentAssemblyService.assembleWorkflows
  - agentAssemblyService.assembleRunner
  - agentAssemblyService.registerAgent
```

入口对每张配置表调用一次 `executionEngine.execute(FlowType.AGENT_ASSEMBLY, context)`。核心业务判断留在 `assembleWorkflows` 中。

```text
没有组合配置 → 本方法正常结束，下一批仍然创建 Runner
有组合配置   → 按原顺序逐条取出定义
               读取已经创建的子 Agent
               sequential → 创建串行组合对象
               parallel   → 创建并行组合对象
               loop       → 创建带迭代上限的循环对象
               未知类型    → 报错，阻止后续注册
               将新组合按名称放回本次装配结果，供下一条定义引用
```

在原项目的 `test-agent.yml` 中，`CodePipelineAgent` 依次组合 `CodeWriterAgent`、`CodeReviewerAgent` 和 `CodeRefactorerAgent`。装配时只需创建这个组合对象。等用户真正发来任务，三个 Agent 才按定义工作。

**两个 parallel 的区别**很重要。调度 YAML 的 `parallel` 表示现在同时调用几个方法。Agent 定义的 `type: parallel` 表示现在创建一个以后能并行运行子 Agent 的对象。后者不允许引擎自行打乱装配顺序。

**保留两个触发点。** `AiAgentAutoConfig` 在启动时装配配置，`WorkflowDomainService.compileRuntime` 在运行期编译后也会装配。两处复用同一装配入口。启动时先准备调度计划，再执行装配。目标设计中，两处改由 `IAgentRegistrationService` 的实现 `AgentRegistrationAdapter` 调用引擎。原启动监听器与工作流服务分别改名为 `AgentStartupListener`、`WorkflowService`。六个步骤由 `IAgentAssemblyService` 提供，避免 Service 直接依赖它。保留 Runner 的上下文插件和工具检查插件。任一步失败都不能把这次不完整的运行时加入缓存，已完成的外部操作另行处理。

### 4.2 工具网关：把不可跳过的规则留在一次调用内

原项目里，`GatewayToolset` 提供可用工具，`GatewayAdkTool` 将模型请求交给 `ToolGateway.invoke`。模型请求可能发生零次、一次或多次，具体工具和参数也要到运行时才知道。

**不建议开放** `checkPermission → claim → dispatch → saveResult` 四个可随意增删的 YAML 步骤。有人删掉前两步，外部调用就可能失去保护。还有两个正常路径无法靠“上一批成功就继续”表达：重复请求需要提前返回，真实调用失败后仍要记下失败。

```mermaid
flowchart TD
    A["模型提出调用"] --> B["ToolGateway.invoke 统一入口"]
    B --> C["校验可信上下文、权限和审批策略"]
    C -->|拒绝| X["停止，不调用外部工具"]
    C -->|通过| D["检查运行状态和上下文版本，原子领取调用权"]
    D -->|未领取| E["返回已有调用状态或结果，不再次分发"]
    D -->|领取成功| F["发布开始事件，按工具类型分发"]
    F -->|成功| G["记录成功和审计结果，发布完成事件"]
    F -->|异常| H["尝试记录失败，发布失败事件"]
```

| 位置 | 放什么 | 为什么 |
|---|---|---|
| Service | `IToolGateway.invoke` 及实现、审批、调用权判断、重复结果处理、分发和审计 | 所有入口都执行同一套检查，业务结果由这里决定 |
| Infrastructure | `GatewayToolset`、`GatewayAdkTool`、MCP 协议、MinIO 访问、审计记录持久化 | ADK 回调与网络协议会变化，业务规则不应跟着改 |
| Local | 启动和回收 Stdio 子进程、解压技能包、读取本机文件 | 本机权限、工作目录和资源释放需要统一管理 |

引擎可以调用 `agentService.invokeAgent`。模型在运行中提出工具请求时，由 ADK 回调进入完整网关。若另一个固定流程确实需要主动调用工具，只暴露一个调用完整网关的 Service 方法。内部的 `dispatch`、MCP 客户端和本地命令执行器都不能注册为可调度步骤。

**异常时不能盲目重跑。** 如果远端已经执行成功，服务端却没来得及保存结果，重新执行整批可能重复产生副作用。网关应根据调用标识确认原结果或进入核对流程。记录审计、保存终态也不能退化成随时可关的日志回调。

### 4.3 同样的判断用于画布工作流和普通项目

- **画布与多 Agent。** YAML 可写“加载定义 → 编译 → 执行”几个固定动作。用户画出的图作为上下文参数传给 `workflowService.executeGraph`。图里谁等谁、运行时选路、父任务等待子任务和回调恢复，都留在专用业务服务中。通用引擎无需认识图节点。
- **报表导出。** 查询状态直接调 Service。不同数据源可并行读取，生成报表在下一批。登记任务与待投递消息需要一起写入时，封装成一次事务操作。即使将来改成命令行触发，也不能只保存任务而漏掉消息。
