# 通用项目架构划分指南

> 版本 1.4 · 九层职责 · 六边形架构 · YAML 屏障式调度
> 适用于 Web、RPC、消息驱动、CLI、数据处理和 Agent 项目。以下用 Java 包和 Maven 模块举例，换语言时保留职责与依赖方向即可。

**拿到一个新需求，先写清楚用户要完成的动作，再决定代码放在哪。** 例如“提交一份报告导出任务”从哪里进来、按什么顺序执行、哪一步真正生成文件、失败后从哪里继续，都应该能从目录和执行入口找到答案。

需要编写项目说明时，按 [决策和目录模板](checklist.md) 记录本项目的取舍，把 `project` 换成项目名。

**先记住一条规则。** YAML 写清“先做谁、谁能一起做、下一步等谁”。Service 保证“能不能做、做几次、失败后怎么办”。简单操作直接调 Service，固定流程用 `executionEngine.execute(FlowType.CHAT_PREPARE, context)`。

**阅读入口**　选型看 3.1，配置与注册看 3.2–3.4，责任树装配看 4.1，工具网关看 4.2，画布执行看 4.3，线程隔离与复用看 [5.5](runtime.md#threadpool)。配套[命名指南](../../codeliu-naming/SKILL.md)、[代码规范](../../codeliu-clean-code/SKILL.md)。本文是架构约定，示例用于指导实现。旧类名只用来说明示例项目的原有实现。

## 1. 一分钟看懂九层

| 目录 | 只问一个问题 | 放什么 | 为什么分开 |
|---|---|---|---|
| `protocol` 协议 | 调用方能传什么、拿到什么？ | Proto、请求和响应 DTO、公开事件、序列化约定 | 内部换表或改流程时，老客户端仍能工作 |
| `trigger` 应用入口 | 谁在什么时机触发业务？ | HTTP、RPC、消息消费者、定时入口、CLI 参数解析 | 不同入口能够执行同一个业务动作 |
| `service` 业务能力 | 系统能做什么，什么条件下允许做？ | 能力接口、业务规则、具体实现、外部能力接口 | 同一种判断只写一次，多个流程都能调用 |
| `model` 数据对象 | 业务中有哪些事实、状态和数据？ | 实体、值对象、命令、结果、上下文、枚举、内部事件 | 用业务自己的语言表达数据，避免绑定网络格式或数据库列 |
| `local` 本地能力 | 需要操作本机的什么资源？ | 文件、进程、命令、压缩包和临时目录 | 集中处理路径、权限、超时和资源释放 |
| `infrastructure` 外部能力 | 如何与其他系统打交道？ | SQL、缓存、消息发送、对象存储、HTTP 客户端和外部 SDK | 外部协议与连接方式变化时，业务规则可以保持稳定 |
| `engine` 调度引擎 | 哪些方法按顺序执行，哪些可以同批执行？ | 读取 YAML、绑定已授权方法、逐批执行并等待 | 读配置就能掌握固定主线，业务判断留在 Service |
| `threadpool` 线程资源 | 谁提供线程，哪些任务必须隔离？ | 创建、复用、队列、拒绝、上下文、监控和回收 | 避免慢任务耗尽其他业务的执行位置，所有调用方按用途共享 |
| `bootstrap` 启动装配 | 服务如何启动、就绪和安全退出？ | 配置、依赖注入、启动任务、关闭顺序 | 只有装配入口需要知道本次运行选用了哪些实现 |

**默认保留 Protocol 和 Trigger 两个入口目录。** 没有 RPC 时，Protocol 可以只放 HTTP 请求、响应与流式事件。纯 CLI 项目可以放参数约定、输入文件格式和退出码说明。其他目录按真实能力启用，不创建没有职责的空包。

## 2. 推荐目录树

以下是逻辑目录。每个自维护目录都放一份 `README.md`，图中省略重复文件、语言固定路径和测试镜像。尖括号表示需要替换的名字，例如 `<业务>` 可以是 `order`、`report` 或 `rag`。

```text
project/
├── README.md                         项目做什么、怎么启动、第一条流程从哪里读
├── project-protocol/
│   ├── <业务>/
│   │   ├── v1/                       同一版本公开接口及其请求、响应、事件
│   │   └── v2/                       发生不兼容变化且需要并存时再建
│   └── common/                       多个公开接口共同使用的分页、错误格式
├── project-trigger/
│   ├── http/<业务>/                   接收 Web 请求和写回流式响应
│   ├── rpc/<业务>/                    实现 RPC 声明，转换参数
│   ├── consumer/<业务>/               接收消息，按处理结果确认或重投
│   ├── job/                          由时钟或调度平台发起业务
│   ├── cli/                          解析命令行参数并输出结果
│   └── security/                     从可信来源识别身份、租户和调用者
├── project-service/
│   ├── api/<业务>/                    对内承诺的业务动作，供入口和流程调用
│   ├── port/<业务>/                   业务需要外部提供的能力
│   │   ├── repository/               以业务语言描述读取和保存
│   │   └── gateway/                  文件、消息、模型、第三方服务等接口
│   └── impl/<业务>/                   实现可独立使用的业务动作及其判断规则
├── project-model/
│   ├── <业务>/
│   │   ├── entity/                   需要持续识别的对象，例如一笔订单
│   │   ├── value/                    按内容比较的值，例如金额和币种
│   │   ├── command/                  系统准备执行的动作及必要参数
│   │   ├── result/                   业务动作完成后产出的结果
│   │   ├── context/                  一次执行中需要传递的信息
│   │   ├── event/                    内部已经发生的事实
│   │   └── enums/                    这个业务允许的类型、状态与错误码
│   └── common/                       确实跨业务共用的身份、追踪标识和错误定义
├── project-local/
│   ├── filesystem/                   本地文件读写和临时工作区
│   ├── process/                      创建子进程、读写标准流、超时与回收
│   ├── archive/                      压缩、解压和路径检查
│   └── environment/                  系统类型、路径和资源情况
├── project-infrastructure/
│   ├── sql/<业务>/
│   │   ├── repository/               实现存取接口，组织查询和原子更新
│   │   ├── dao/                      实际操作数据库的接口
│   │   ├── po/                       映射数据库表和查询结果
│   │   └── converter/                在表记录和业务对象之间转换
│   ├── cache/                        缓存读写、过期和失效
│   ├── messaging/                    发送、记录待发送消息和失败重投
│   ├── client/<外部系统>/             第三方请求、返回值、超时与错误转换
│   ├── storage/                      对象存储和远端文件
│   └── observability/                连接日志、指标和追踪平台
├── project-engine/
│   ├── core/                         只处理配置与批次，跨项目复用
│   │   ├── ExecutionEngine.java      从只读计划表查找流程，逐批执行并等待
│   │   ├── FlowLoader.java           解析 YAML，检查配置并分组
│   │   └── MethodResolver.java       将已授权的步骤名称绑定到服务方法
│   ├── FlowType.java                 当前项目允许启动的固定流程枚举
│   └── src/main/resources/flows/      开发者维护的流程配置，与用户画布隔离
│       ├── chat/prepare.yaml         并行准备历史、附件和检索证据
│       └── agent/assembly.yaml       按依赖顺序装配 Agent
├── project-threadpool/               全项目自管线程资源的统一归属
│   ├── PoolId.java                   本项目有哪些独立用途
│   ├── config/
│   │   └── PoolSpec.java             描述并发、队列、拒绝方式和空闲回收
│   ├── core/
│   │   ├── PoolRegistry.java         按用途注册和复用，防止重复创建
│   │   ├── PoolFactory.java          创建工作池和定时器
│   │   └── NamedThreadFactory.java   给线程命名，便于定位问题
│   ├── context/
│   │   ├── TaskContextSnapshot.java  保存和恢复身份、追踪信息
│   │   └── TraceableThreadPoolExecutor.java  任务提交时绑定上下文
│   ├── monitor/
│   │   └── PoolMetrics.java          暴露排队、拒绝和执行耗时
│   └── lifecycle/
│       └── PoolLifecycle.java        停止提交、等待和回收
├── project-bootstrap/
│   ├── config/                       读取配置并选择实现
│   ├── lifecycle/                    统一安排启动阶段和关闭顺序
│   ├── startup/                      调用业务接口完成初始化
│   └── Application.java              进程入口
├── database/                         初始化、升级、历史数据补齐、回退和核查
├── deployment/                       镜像、环境示例、部署脚本
├── docs/                             架构、执行流程、取舍和排障记录
└── tools/                            可以独立运行的研发工具
```

- 对外 Proto 按业务和版本放在一起。同一目录中的服务声明、消息和事件应能共同说明整个接口。只把多个业务都需要且含义一致的定义放进 `common`。如果通过 Proto 生成代码，不手工维护同一份 DTO。
- Java 工程保留 `src/main/java`、`src/main/resources` 和 `src/test/java`。MyBatis XML 按业务放进 `src/main/resources/mybatis/mapper/<业务>`。测试目录尽量与被测代码同名。
- 前端、评测和独立工具按需增加 `project-web`、`project-benchmark` 等工程。它们不加入后端运行依赖。
- 一个小业务只有三个类时，可以直接放在同一业务包。等职责真正分开，再建子目录。
