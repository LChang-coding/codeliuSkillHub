## 方法、评审与可复制模板

[六步起名](#steps) · [动词速查](#verbs) · [类与目录](#types) · [变量与数据](#values) · [跨层示例](#example) · [旧名与新名](#cases) · [改名与验收](#review) · [新项目模板](#template)

**先写调用，再给它起名。** 遮住实现，读一遍调用。看代码的人应该能判断这次操作会改变什么、什么时候算完成、遇到意外应该怎么办。

比如用户点了“取消导出”，后台任务可能还在写文件。这时，下面两行代码应当出现在不同的位置。

```java
// 用户发起取消，界面此时只能显示“正在取消”。
exports.requestCancellation(exportId);

// 执行者确认写入已停止并清理临时文件后，才把任务标为“已取消”。
exports.markCancelled(exportId);
```

只写一个 `cancel()`，调用者容易在请求刚被接收时就显示“已取消”。如果操作确实会等到任务停止才返回，直接用 `cancelAndWait()` 就很清楚。**选名字，先找出调用者最容易猜错的那件事。**

[返回场景索引](index.md#catalog)

<a id="steps"></a>
## 1. 六步起名

方法借鉴了 [Swift 官方 API 设计指南](https://www.swift.org/documentation/api-design-guidelines/#fundamentals)对调用处可读性的强调。业务用词参考 [Martin Fowler 对统一语言的说明](https://martinfowler.com/bliki/UbiquitousLanguage.html)，缩小同义词范围的做法参考 [Google AIP-190](https://google.aip.dev/190)。下表是面向日常开发整理的操作步骤，换语言仍然适用。

| 步骤 | 具体做法 | 以导出报表为例 |
|---|---|---|
| 1. 说一句业务话 | 写出谁对什么做什么，用户马上能看到什么。沿用产品和业务人员熟悉的词 | 用户提交报表导出请求，马上拿到任务编号，稍后下载文件 |
| 2. 写出调用处 | 暂时不写类和实现，只写调用者真正会写的那一行 | `ExportId id = exports.submit(request)` |
| 3. 找到相反情况 | 找出最可能误判的两个结果，问同一个名字能否把它们分开 | 已排队和文件已生成是两个状态。把提交叫作 `generateFile` 会让人过早下载 |
| 4. 选固定词汇 | 从本项目的词典取词。同一个含义选一个常用词，不同动作保留区别 | submit 表示受理，generate 表示生成，download 表示取回已有文件 |
| 5. 试着删词 | 每次只去掉一个词。调用者还能选对操作就删，出现歧义就放回去 | `exports.submitExportRequest(request)` 可缩为 `exports.submit(request)`。单独出现在日志中的 `ExportRequest` 仍应保留 Export |
| 6. 用反例验收 | 让没看实现的人预测结果，再用返回类型、测试和实际行为核对 | 暂停后台执行者。提交仍返回编号，文件仍不可下载。测试名可写 `submitReturnsIdBeforeFileIsReady` |

**名字、类型、注释各承担一部分信息。** 名字说清动作和最重要的区别。类型表达能拿到什么，例如 `Optional<Report>`、`ExportId`、`CompletionStage<Report>`。注释解释超时、例外、权限和特殊原因。若名字需要用“然后”连接三个没有共同结果的动作，先检查函数职责。

### 两个名字都说得通时怎么选

依次检查四件事，前一项优先。

1. **说真话。** 会写库的函数不能伪装成普通查询。只有发送取消信号的函数不能承诺已经停止。
2. **不会选错。** 把相邻的方法放在一起。删除原件与解除关联、领取任务与查看任务都要能区分。
3. **找得到。** 用户说“退款”，代码、错误码和测试里就应当能搜到同一个业务词。跨业务确实有不同含义时加范围，例如 `PaymentStatus` 和 `DeliveryStatus`。
4. **够简短。** 前三条都满足后再选短的。为了少写几个字母而丢掉计量单位、权限范围或完成时机，不值得。

[返回场景索引](index.md#catalog)

<a id="verbs"></a>
## 2. 方法先选动词

通常用“动作 + 对象 + 必要条件”。接收者已经说清对象时，可以直接写 `orders.findById(id)`。以下约定适用于新建内部方法。覆盖框架方法、实现既有协议时，优先遵守原有语义。公开 RPC 还可参考 [Google AIP-136](https://google.aip.dev/136)。

| 想表达什么 | 选什么名字 | 最容易出错的地方 |
|---|---|---|
| 读已有属性 | `getTitle()` | 读属性时意外联网。需要远端加载时用 `loadReport()` |
| 查一个，允许缺失 | `findById(id)` | 用返回类型明确空结果，避免查不到与查询故障混在一起 |
| 必须存在才能继续 | `requireOrder(id)` | 缺失会中止当前操作，写明错误类型 |
| 查多个、分页、计数、判断有无 | `listOrders`、`pageOrders`、`countOrders`、`existsById` | 判断有无无需把所有订单加载到内存 |
| 创建业务对象、插入记录、修改已有对象 | `createOrder`、`insertOrder`、`updateOrder` | 新增和覆盖的后果不同。只有两种情况都允许时才考虑 `save`，并注明冲突规则 |
| 删除原件、解除关系 | `deleteFile`、`unlinkAttachment` | 从消息移除附件，不应顺手删除别人仍在使用的文件 |
| 检查、要求、领取 | `canExecute`、`requirePermission`、`tryClaimTask` | 前两者只判断，第三个可能把任务归到自己名下。竞争失败属于正常结果时用 try |
| 解析、转换、组装、选择 | `parseCsv`、`toResponse`、`assemblePrompt`、`resolveTarget` | 输入是原始文本、另一种结构还是候选集合，决定用哪个词 |
| 提交、执行、等到完成 | `submit`、`execute`、`awaitCompletion` | 返回任务编号只能证明已受理。异步接口还要说明等待对象、取消和超时 |
| 发布、补发、重试、恢复 | `publishEvent`、`streamEventsAfter`、`retryUpload`、`resumeUpload` | 重新执行动作和读取已有结果风险不同。继续上传要保留进度，重试则需说明是否从头开始 |
| 预占、结算、归还额度 | `reserve`、`settle`、`release` | 只读统计可以叫 `getUsage`，预占会改变剩余额度，名字要让人看出差异 |

### 名字救不了的两种调用

```java
// 仅看调用处，无法判断两个布尔开关分别控制什么。
reports.export(reportId, true, false);

// 把容易选错的行为写在调用处，调用者能看出导出范围与格式。
reports.export(reportId, ExportScope.VISIBLE_ROWS, FileFormat.CSV);

// 两个字符串顺序颠倒也能编译，形参写得再清楚也保护不了调用者。
transfers.send(firstId, secondId, amount);

// 用带业务含义的参数表达方向。若两者类型相同且后果严重，再考虑专用类型。
transfers.send(sourceAccountId, destinationAccountId, amount);
```

以上为独立的写法示例。实际重构前先核实开关和参数的真实含义，保持原行为不变。

[返回场景索引](index.md#catalog)

<a id="types"></a>
## 3. 目录、文件、类与接口

**目录回答“在哪个业务找”，类型回答“找到它能做什么”。** 先用一个稳定名词标记业务，再按真实分工增加子目录。例如 `report/export` 已经能解释用途，无需继续堆 `reportexport/helper/common`。若同一个包只有两个紧密协作的类，直接放在一起即可。

类名通常由“业务对象 + 必要限定词 + 一个主要职责”组成。例如 `ReportCsvWriter`。类型经常脱离包名单独出现在调用处、日志和异常里，要保留足够的业务信息。

| 选择依据 | 常用角色 | 例子和分界 |
|---|---|---|
| 谁触发业务 | Controller、Consumer、Job | `ExportController` 收 HTTP，`ExportRequestedConsumer` 收消息，`ExportCleanupJob` 到点触发 |
| 谁决定业务行为 | Service、Policy、Validator | `ExportService` 完成用例，`RetentionPolicy` 决定保留多久，`ExportRequestValidator` 检查输入是否合法 |
| 谁创建、组装或选择 | Factory、Builder、Assembler、Resolver | Factory 创建，Builder 逐步构造，Assembler 汇总已有材料，Resolver 从候选项中选择。选已有实例的类不必叫 Factory |
| 谁访问外部能力 | Port、Adapter、Client、Gateway | Port 描述业务所需能力，Adapter 实现该约定，Client 处理远端协议，Gateway 统一控制一类能力的访问入口 |
| 谁读写数据 | Repository、Dao、Mapper、Converter | Repository 表达业务存取，Dao 执行数据库操作。框架用 Mapper 绑定 SQL 时，纯结构转换优先用 Converter 以免混淆 |
| 谁分发、执行与管理 | Dispatcher、Executor、Registry | 分配工作、执行工作、按名称登记查找是三种职责。若一类兼做三件事，先检查有无独立的更改原因 |
| 谁接线、谁保存参数 | Config、Properties | `ThreadPoolConfig` 连接组件，`ThreadPoolProperties` 读取外部参数。只有参数的对象不应自行创建线程 |

**后缀只在提供信息时才加。** `PoolId`、`Money`、`RetryBudget` 已经明确，不必再加 Manager 或 Helper。碰到 `CommonUtils` 时，先列出实际方法。若全是日期格式转换，可叫 `DateFormatter`。若混有权限、格式和查库，应先把它们归回各自的业务。

### Java 项目的默认写法

Java 类型与方法的基本形式参考 [Java 17 语言规范第 6.1 节](https://docs.oracle.com/javase/specs/jls/se17/html/jls-6.html#jls-6.1)。下面的词数、长度与前后缀属于团队约定，可在新项目开始时调整。

- **包和文件。** Java 包名用小写，每段通常 1～2 个语义词。一个顶级类型对应一个同名文件，便于从堆栈直接定位。
- **类型。** 使用 UpperCamelCase，推荐 2～4 个语义词、30 个字符以内。第 6 个词或超过 45 个字符时必须复核职责。准确的测试名、协议固定名可例外。
- **方法和变量。** 使用 lowerCamelCase。常量使用 UPPER_SNAKE_CASE，例如 `MAX_RETRY_ATTEMPTS`。如果数值只包含首次执行之后的重试次数，改用 `MAX_RETRIES`，并写清计数起点。
- **接口。** 本项目保留 `IXxxService`、`IXxxRepository`、`IXxxDao`。新外部能力用 `XxxPort`，技术实现用 `XxxAdapter`。其他项目沿用已有一致约定，无需单为命名添加接口或转发类。
- **缩写。** 本项目写 `Rag`、`Mcp`、`Sse`、`Adk`、`Api`、`Jwt`、`Id`，保留既有 DTO、PO、VO 和第三方品牌拼写。每个缩写在词典里只收录一种常用写法。
- **版本。** 新旧协议必须同时存在时用 `v1`、`v2` 标记边界。不要把实现命名为 `NewService`、`Final2` 或 `OptimizedManager`，因为下一轮改动会使名字失效。

[返回场景索引](index.md#catalog)

<a id="values"></a>
## 4. 变量、状态与数据对象

| 类型 | 建议写法 | 读者能判断什么 |
|---|---|---|
| 单个对象 | `currentNode`、`previousStatus` | 在当前操作中扮演什么角色 |
| 集合与索引 | `messages`、`allowedToolIds`、`agentsById`、`messagesBySessionId` | 保存什么，如何查找，是否一对多 |
| 布尔值 | `isRunning`、`hasPermission`、`canExecute`、`shouldRetry`、`needsApproval` | 区分现状、持有、能力、规则和需要。优先正向表达，减少双重否定 |
| 时间和大小 | `expiresAt`、`businessDate`、`timeoutMs`、`sizeBytes` | 时间点、日期、时长和单位。类型已用 Duration 表达时可直接叫 timeout |
| 数量与额度 | `maxAttempts`、`attemptsUsed`、`attemptsRemaining` | 上限、已用和剩余有不同的边界条件 |
| 状态与事件 | `CANCEL_REQUESTED`、`CANCELLED`、`ExportCancelled` | 请求已接收、任务已停止、这一事实已发生。不要用一个布尔标志折叠多个阶段 |

**数据对象先看生命周期。** 用一笔导出任务举例。

| 名称 | 放什么 | 为什么值得区分 |
|---|---|---|
| `ExportRequestDTO` | 客户端可提交的字段 | 用户无权指定服务端确认的租户和执行身份 |
| `ExportCommand` | 经过确认的动作和执行参数 | 一条命令表达准备做什么，不能当作完成证明 |
| `ExportTaskEntity` | 有持续身份、可跟踪进度的任务 | 同一任务会经历排队、执行和结束 |
| `ExportContext` | 一次执行中传给后续步骤的信息 | 本次作业结束后就能释放，不能充当全局状态 |
| `ExportResult`、`ExportCompleted` | 前者给调用方结果，后者通知订阅者已完成 | 两者的接收者、保存时间与兼容要求可能不同 |
| `ExportTaskPO` | 数据表记录 | 存储列可演进，不应直接扩大外部响应范围 |

这是一张选词表。只在格式、权限、生命周期或职责确实不同时增加对象。内部 `Command`、`Result`、`Context`、`Event` 已经说明数据角色，通常无需再叠加 Entity。

[返回场景索引](index.md#catalog)

<a id="example"></a>
## 5. 把名字串起来读一次

下面是一次“提交报表导出”的设计示意。读者应能看出请求在哪儿结束，实际工作什么时候完成。

```text
ExportController.submit              接收范围和格式
  → ExportService.submit             校验权限，准备任务
    → ExportRepository.insert        保存可追踪的任务记录
  ← ExportService.submit             确认登记成功，返回任务编号

后台执行者稍后领取任务
  → ExportRepository.tryClaim        判断是否取得本次执行权
  → ReportCsvWriter.write            生成文件内容
  → FileStoragePort.upload           将文件交给存储系统
  → ExportRepository.markCompleted   写入最终文件位置并确认完成
```

把上面一组名字换成 `handle`、`process`、`doWork`、`save`，读者就很难判断哪个方法会写文件，哪个方法会把任务标为成功。

**测试名必须能揭示错误。** 类名写被测对象或完整行为，方法名写条件和可观察结果。例如 `ExportServiceTest` 中的 `uploadFailureLeavesTaskIncomplete`。只有 main 的手工样例叫 Demo，需要配合测试运行的替身可用 Fake 或 Stub。打印“执行成功”不能替代断言。

[返回场景索引](index.md#catalog)

<a id="cases"></a>
## 6. 当前项目中的命名取舍

以下取自 Agent 项目 V1.4 的重构规划。旧名称用来定位原实现，建议名称尚未应用到源码。

| 旧名称或说法 | 建议名称 | 保留了什么重要差异 |
|---|---|---|
| `IArmoryService` | `IAgentRegistrationService` | 负责发起整次装配并注册。另一个 `IAgentAssemblyService` 只提供流程里的六个步骤，不能把整条流程注册成自己的一步 |
| `DefaultMcpClientFactory` | `McpToolFactoryResolver` | 实际动作是从已有工厂中选一个，真正连接服务的是选中的工厂 |
| `ParentWaitAllFinalizationService` | `ParentDraftService` | 子任务尚未全部返回时保存草稿，草稿不能冒充最终答案 |
| `RagToolInvocationBudgetStore` | `RagToolBudget` | 包含预占、结算和回滚。叫 Tracker 容易让人以为只做统计 |
| “冻结” | `selectedWorkflowVersion`、`allowedBindingIds`、`readOnlyEvidence` | 固定版本、限制权限范围、禁止修改集合是三种保证。只读集合也不能保证元素完全不可变 |
| “回放” | `streamEventsAfter`、`resultForDuplicateCall` | 一个补发事件，一个返回已有结果，两者都不应该重做外部操作 |
| `RagLease` | 保留，字段用 `owner`、`expiresAt` | 持有人和到期时间确实决定任务能否被接管。旧任务能否回写，还要单独检查执行编号 |

[返回场景索引](index.md#catalog)

<a id="review"></a>
## 7. 改名前后的评审清单

- [ ] **只看调用处。** 读者能否分清查询与写入、提交与完成、缺失与错误？读者猜错时，先查名称与真实行为是否一致。
- [ ] **对照相邻名字。** 两个同义词是否表达同一个动作？如果一个方法叫 `find` 却在缺失时自动创建，先厘清契约再改名。
- [ ] **找出真正的引用。** 检查 Java 调用、注解、反射、Bean 名、YAML 步骤、MyBatis 映射、CLI 参数、脚本、监控查询和历史记录。没有直接引用也可能由配置加载。
- [ ] **划出兼容范围。** 例如 `MyTestPlugin` 可改成 `AgentDebugPlugin`，旧配置仍使用 `myTestPlugin`。先保留注册别名，验证旧配置可以启动。公共 JSON 键、事件名、工具名和数据库列名另行迁移。
- [ ] **将纯改名与行为修改分开。** 先编译、检查测试发现列表，再验证旧请求、旧数据和旧配置。之后才调整实现，出问题时能单独回退。
- [ ] **找一个反例。** 手动或自动证明“提交成功但文件尚未生成”“收到重复请求但没有再次扣费”等最容易误判的情况。
- [ ] **决定是否值得改。** 若新旧名字对使用者同样清楚，且改名会迫使多个客户端一起升级，保留原名并记录原因。

[返回场景索引](index.md#catalog)

<a id="template"></a>
## 8. 新项目可以直接复制的模板

### 团队词典

先收录第一个业务流程中最容易混淆的词，遇到真实分歧再扩充。在同一业务范围内，一个概念选一个首选词。两个团队说的“用户”含义不同时，先区分购买人、收件人或操作人，再决定是否共用类型。

| 中文业务词 | 首选英文 | 准确定义 | 容易混淆的词 | 调用例子 |
|---|---|---|---|---|
| 受理导出 | submit | 已登记并能返回任务编号 | complete 表示已完成 | `exports.submit(request)` |
| 领取任务 | tryClaim | 尝试取得执行权，竞争失败是正常结果 | find 仅读取记录 | `tasks.tryClaim(id)` |
| 待填写 | | | | |

### 单次命名决策

```text
用户会怎样描述这个动作？
代码将在哪一行被调用？
正常情况下返回什么，什么时候算完成？
如果找不到、超时或重复调用，调用者应该看到什么？
最容易被误解的副作用是什么？
两个候选名称分别让读者预期什么？
最终名称与理由是什么？
哪些外部名称必须继续兼容？
哪个测试可以证明名字说的是真话？
```

### 给 AI 编程工具的简短指令

> 先读项目词典和真实调用点。写出正常调用与一个容易误判的反例，再提出名称。沿用已有业务词，明确区分读取与写入、尝试与保证、提交与完成。若名称过长，先检查职责和重复信息。改名时列出旧名、新名、理由、受影响的配置与兼容验证。没有明确收益就保留原名。不要为了满足后缀规则新增类。

**最后读一次调用。** 若读者还得打开实现，才能判断这行代码会不会做一件昂贵、不可撤销或需要等待的事，就还值得改进。

[返回场景索引](index.md#catalog)
