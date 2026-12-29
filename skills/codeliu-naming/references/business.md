<a id="part-a"></a>
## A · 业务场景 · 从用户的动作找名字

<a id="scene-auth"></a>
### A01 · 账号、登录与租户

**auth · account · tenant**　“用户”可能指登录凭据对应的账号、操作者或被管理的成员。先把这三种人分开。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 注册一个新账号 | `accounts.register(request)` | 若只给已有账号增加租户成员关系，用 `addTenantMember`。成员可以加入多个租户，没必要注册多个账号。 |
| 校验登录凭据并建立登录状态 | `auth.login(credentials)` | 只核验密码用 `verifyPassword`。登录还可能发令牌、记录时间，调用方需要知道会改变状态。 |
| 用刷新凭据换新令牌 | `tokens.refresh(refreshToken)` | 如果明确使旧刷新凭据失效并签发下一份，内部步骤叫 `rotateRefreshToken`。`refresh` 本身不承诺轮换。 |
| 读取当前登录人 | `auth.currentUser()` | 管理员查看指定账号用 `users.findById(targetUserId)`。`current` 表示身份取自可信上下文。 |
| 管理员调整另一个成员的角色 | `changeMemberRole(actor, memberId, newRole)` | 不要把操作人和目标成员都叫 `userId`。`actor` 承担操作责任，`memberId` 标记被修改的人。 |
| 用户知道旧密码并主动更换 | `changePassword(currentPassword, newPassword)` | 忘记密码后凭证明重设用 `resetPassword`。两条路径验证的前提不同。 |
| 查看租户内能否操作资源 | `canManageAsset(actor, asset)` | 若失败会中断调用，用 `requireAssetAccess`。调用者不应把抛错方法写进普通布尔判断。 |
| 本机退出与全端退出 | `logoutCurrentSession()` | 撤销该账号所有登录凭据时用 `revokeAllSessions`。只清网页缓存可称 `clearLocalSession`，不能暗示远端已退出。 |

**对照源码**　`changePassword` 会把旧密码和已存的密码摘要做校验。这里的 `change` 准确表达了前提，改成 `reset` 会让人误以为它也适用于忘记密码。

源码入口　`AuthService.register` L52 · `AuthService.refresh` L110 · `AuthService.changePassword` L152

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-agent"></a>
### A02 · Agent 配置、装配与注册

**agent**　先分清是在编辑配置、创建运行对象，还是让外部可以找到它。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 在模板目录里搜索 `Agent` | `agentCatalog.search(keyword)` | 精确按编号取一项用 `findById`。搜索可能返回多项，不能暗示唯一命中。 |
| 判断当前租户是否已启用某个 `Agent` | `isAgentEnabled(tenantId, agentId)` | 判断当前人能否使用要叫 `canUseAgent`，还要考虑身份和权限。启用不等于有权调用。 |
| 把默认设置与租户覆盖合成有效配置 | `resolveEffectiveConfig(defaults, overrides)` | 只是读租户覆盖记录时叫 `findTenantOverride`。没有覆盖记录不代表没有有效配置。 |
| 接收一张装配配置表 | `AgentAssemblySpec` | 传给一次执行并持续填入产物的是 `AgentAssemblyContext`。`Spec` 写所需材料，`Context` 记录这次做到哪里。 |
| 选择已经存在的模型 | `resolveModel(request, node, defaults)` | 若真正创建模型客户端，用 `createModelClient`。前者可以只读，后者可能建立连接。 |
| 按配置组装串行、并行或循环组合 | `assembleCompositeAgent(spec)` | 运行一个组合时用 `runCompositeAgent`。构造并行对象不会立即执行它的子任务。 |
| 执行整次装配并发布可用实例 | `agentRegistration.assembleAndRegister(spec)` | 只向注册表写入完成品用 `registry.register(agentId, runner)`。不能把整条装配流程当作其中一个步骤。 |
| 应用就绪时预装 `Agent` | `AgentStartupListener` | 只接收开关、初始配置路径的类用 `AgentStartupProperties`。监听器有触发时机，参数对象没有。 |

**对照源码**　`isEnabled` 在没有租户覆盖记录时允许静态 `Agent` 使用。若改叫 `hasOverride`，就把“查到一条配置”误当成“当前已启用”。

源码入口　`AgentAvailabilityService.isEnabled` L107 · `ArmoryService.acceptArmoryAgents` L60 · `AiAgentAutoConfig.onApplicationEvent` L23

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-session"></a>
### A03 · 会话、消息与历史记录

**session**　一次会话可以容纳多条消息和多次运行。不要用一个 `id` 同时代表这三件事。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 创建空白会话 | `sessions.create(command)` | 如果会沿用已有会话，用 `findOrCreateSession`。调用者要知道重复请求会不会产生一条新记录。 |
| 只验证归属，不取得写锁 | `requireSessionAccess(actor, sessionId)` | 后续写入必须串行并且确实加锁，才用 `lockSessionForUpdate`。锁会延长其他请求的等待。 |
| 按顺序追加用户消息 | `appendUserMessage(sessionId, message)` | 更新一条已存在的消息用 `editMessage`。`append` 说明保留原顺序和原内容。 |
| 写入助手的最终回复 | `appendAssistantMessage(sessionId, reply)` | 仍在生成的内容叫 `draftReply` 或 `partialText`，不能称为 `finalAnswer`。 |
| 读取指定序号之前的一页历史 | `listMessagesBefore(sessionId, beforeSequence)` | 向前追新内容用 `listMessagesAfter`。若包含边界值应写 `fromSequenceInclusive`，避免多一条或少一条。 |
| 只保留某次运行之前可见的历史 | `historyCutoffSequence` | 界面当前翻页位置叫 `pageCursor`。前者决定模型能看到什么，后者只决定下一页读哪里。 |
| 标记某轮消息后续不再参与上下文 | `invalidateRunMessages(runId)` | 彻底删除记录用 `deleteRunMessages`。失效后记录还可能用于排查和审计。 |
| 删除整个会话 | `sessions.delete(sessionId)` | 关闭网页标签用 `closeSessionTab`。关闭页面不应让人误以为历史数据已删除。 |

**对照源码**　`invalidateRunMessages` 同时接收 `sessionId`、`runId` 和原因。它针对会话中的一轮，不能缩写为 `clearSession`，否则读者容易误判影响范围。

源码入口　`SessionDomain.createSession` L55 · `SessionDomain.appendAssistantMessage` L164 · `SessionDomain.invalidateRunMessages` L250

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-chat"></a>
### A04 · 聊天、流式回复与断开连接

**chat**　用户按一次发送，系统会经历接收、生成、推送和持久化，四个阶段的“成功”含义不同。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 发送消息并等到完整回复 | `chat.reply(request)` | 若只收件排队并返回运行号，用 `submitMessage`。拿到编号时还没有正文。 |
| 边生成边返回内容 | `chat.streamReply(request)` | 只订阅已经运行中的任务用 `subscribeToRun(runId)`。重新订阅不应新建一轮对话。 |
| 浏览器发来文本及附件编号 | `ChatRequestDTO` | 追加服务端确认的用户、租户与运行范围后用 `ChatCommand`，避免误信客户端传来的身份。 |
| 将一个文本增量推给网页 | `writeTextDelta(delta)` | 若每次给的是完整累计正文，用 `replaceMessageText(fullText)`。搞反会导致界面重复拼接。 |
| 收集工具调用、引用、正文等平台事件 | `AgentStreamEvent` | 只有纯文本才叫 `TextDelta`。类型名过窄会让后续处理丢掉工具状态。 |
| 用户关闭页面，只解除当前订阅 | `unsubscribeFromRun(runId)` | 若还要求终止后台计算，用 `requestCancellation`。`SSE` 连接结束不能自动解释为用户取消。 |
| 本轮生成结束，回复尚未写入历史 | `generationFinished` | 数据库写入完成后才叫 `replySaved`。生成成功不等于刷新页面后可见。 |
| 内部工作流给某个节点发送消息 | `handleWorkflowMessage(command)` | 若是用户主动输入应走用户消息入口。名称需提示身份来源，不让内部消息冒充自然人。 |

**对照源码**　`chatStream` 创建 `SseEmitter` 后会先发送链路信息。前端已经收到事件时，模型可能一个字也没返回。首事件耗时和首字耗时要分开记。

源码入口　`AgentServiceController.chat` L247 · `AgentServiceController.chatStream` L363 · `ChatService.handleWorkflowMessage` L513

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-run"></a>
### A05 · 运行、取消、干预与重试

**run**　点击取消后，业务记录和后台线程可能在不同时刻结束。先问清界面究竟要展示哪一个事实。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 创建一次全新的执行 | `runs.start(command)` | 允许沿用未完成执行时用 `startOrResume`。新建和恢复会产生不同的运行编号与重复执行风险。 |
| 用户发出停止请求 | `requestCancellation(runId)` | 只写入请求时用 `CANCEL_REQUESTED`。不能因为接口已返回就显示任务已结束。 |
| 产品要求等清理结束才算停止，当前仍在清理 | `CANCELLING` | 按这种约定，等到确认停下再用 `CANCELLED`。若要独立表示线程已经退出，用 `workerExitedAt`。 |
| 收到新指令并改变正在生成的内容 | `steerRun(runId, instruction)` | 如果完全抛弃旧执行再开一轮，用 `replaceRun` 或 `startSuccessorRun`。普通文本编辑用 `editMessage`，避免暗示会干预运行。 |
| 旧任务已经被后继任务取代 | `SUPERSEDED` | 用户主动停止用 `CANCELLED`。被取代需要能查到 `successorRunId` 以解释后续结果。 |
| 判断某个运行当前是否允许继续 | `canContinue(run, revision)` | 要在写库时拒绝过期结果，用 `updateIfRevisionMatches`。刚才查过不代表提交时仍有效。 |
| 把最终回复与成功状态一起提交 | `completeWithAssistantMessage(runId, reply)` | 若仅更新状态，叫 `markCompleted`。只有真正原子提交才让名字和事务承诺对应。 |
| 重新发起一次失败尝试 | `retryRun(runId)` | 按已保存进度继续用 `resumeRun`。重试要说明哪些外部调用可能再次发生。 |

**对照源码**　`cancel` 的正常路径会从 `CANCEL_REQUESTED` 写到 `CANCELLED`，再用 `interruptAfterCommit` 安排提交后中断。这里的 `CANCELLED` 表示业务已取消，不能据此断言线程已退出。这里没有经过 `CANCELLING`。

源码入口　`RunControlService.startOrResume` L214 · `RunControlService.steer` L290 · `RunControlService.cancel` L514

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-context"></a>
### A06 · 上下文、长期记忆与压缩

**context**　把“读取了什么”“选择了什么”“最终发给模型什么”分开命名，避免重复加载与重复扣减预算。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 读取已保存的对话历史 | `memory.loadHistory(context)` | 只在现有列表中按序截取用 `selectRecentMessages`，避免读者误以为又查了一次库。 |
| 查看上下文预计占用，不写新记忆 | `previewContext(request)` | 若会持久化新摘要，改用 `compactAndSaveMemory`。预览不应偷偷改变下一轮输入。 |
| 估算文本占用的 `Token` 数 | `estimateTokenCount(text)` | 调用精确分词器后才能按其约定用 `countTokens`。按字符估算要让调用方知道误差。 |
| 给历史、附件和证据分配额度 | `allocateContextBudget(limit, candidates)` | 仅查还剩多少用 `remainingTokens`。分配动作会影响各部分能拿到的容量。 |
| 按优先级选择放得下的完整片段 | `selectFragmentsWithinBudget(fragments, budget)` | 若会截断单个片段，用 `truncateFragment`。结构化记忆被截断可能不再合法。 |
| 将已选材料组装为最终输入 | `contextService.buildPrompt(context)` | 只收集某一路材料时用 `collectEvidence` 或 `loadAttachments`。不要把查询和组装都叫 `assemble`。 |
| 安排后台压缩 | `submitCompaction(sessionId)` | 要等压缩完成才能继续时用 `compactSynchronously`。提交消息成功只是任务开始前的一步。 |
| 历史内容变化，标记旧上下文不可复用 | `invalidateContext(sessionId, revision)` | 若同时删除缓存条目，内部可叫 `evictCachedContext`。版本失效与物理清除的时机可以不同。 |

**对照源码**　`preview` 与正式组装共用 `assembleInternal`，第二个参数 `readOnly` 为真。对外保留 `preview`，比让调用者猜 `assembleInternal(request, true)` 的含义更清楚。

源码入口　`ConversationMemoryService.preview` L148 · `ConversationMemoryService.compactTask` L357 · `ContextAssembler.assemble` L32

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-asset"></a>
### A07 · 附件、原件与对象存储

**asset · storage**　区分用户看到的附件、数据库元数据、实际存储对象和本地临时文件。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 接收聊天附件 | `assets.uploadChatAttachment(file)` | 若只记录已上传文件的信息，用 `registerAsset`。上传包含真实数据传输和失败重试。 |
| 查看附件名、类型和大小 | `findAssetMetadata(assetId)` | 取回正文用 `downloadAsset`。查元数据不应该无意中下载大文件。 |
| 校验当前人拥有附件 | `requireOwnedAsset(actor, assetId)` | 共享用户可能仅有读权限，那个场景用 `requireReadableAsset`。拥有与可读的范围不同。 |
| 把已有附件挂到消息上 | `bindToMessage(assetId, messageId)` | 复制一份文件时用 `copyObject`。建立关联不应增加存储占用。 |
| 从消息移除附件 | `unlinkAttachment(messageId, assetId)` | 逻辑删除资产用 `markAssetDeleted`，物理清理存储用 `deleteObject`。三者影响范围逐级扩大。 |
| 将远端对象写到指定临时路径 | `downloadToFile(objectKey, targetPath)` | 返回可读取的流用 `openObjectStream`，同时说明由谁关闭。路径与流的生命周期不同。 |
| 区分附件编号、对象键和本地路径 | `assetId` / `objectKey` / `localPath` | 三者即使都是字符串也不要互换。用户传入的文件名另叫 `originalFileName`。 |
| 提取文档里可用于提示词的文字 | `extractText(document)` | 输出章节、表格和标题层级时用 `parseDocument`。后者要保留结构，不能只给纯文本。 |

**对照源码**　`bindToMessage` 接收已有附件编号列表，先整理编号并检查数量。它的输入里没有文件内容，命名成 `upload` 会误导调用者重复传文件。

源码入口　`AssetService.uploadChatAttachment` L145 · `AssetService.bindToMessage` L319 · `MinioObjectStorageService.downloadToFile` L169

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-share"></a>
### A08 · 分享、预览、导入与撤销

**share**　分享是一份独立授权，导入副本可能已经拥有自己的生命周期。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 创建分享入口 | `shares.create(sessionId)` | 创建成功返回 `shareId`，给外部访问者使用的凭据叫 `shareToken`。访问凭据不应写入公开日志。 |
| 查看即将导入的内容 | `previewShare(token)` | 真正创建新会话用 `importCopy`。预览不能增加会话条数。 |
| 取回一份可下载的导出内容 | `downloadExport(token)` | 生成新的导出文件叫 `buildExportDocument`，二者在是否重新生成上有差异。 |
| 把他人分享的会话另存为自己的副本 | `importSessionCopy(token)` | 只打开原始共享视图用 `openSharedSession`。导入后用户预期能独立编辑。 |
| 导入前提醒工具权限差异 | `requiresToolAccessConfirmation` | 用户已经确认用 `toolAccessRiskConfirmed`。需要确认与已确认是两个事实。 |
| 使分享链接无法再使用 | `revokeShare(shareId)` | 删除原会话用 `deleteSession`。撤销无法追回别人已经下载的副本。 |

**对照源码**　`importCopy` 有一个重载接收 `confirmToolAccessRisk`，省略时传入 `false`。复查这段代码时，要把“用户已确认风险”和“用户拥有工具权限”分开。

源码入口　`SessionShareService.preview` L130 · `SessionShareService.importCopy` L153 · `SessionShareService.revoke` L169

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-rag-admin"></a>
### A09 · 知识库、上传与删除任务

**rag · 知识库管理**　用户上传的是文件，在库里看到的是文档，后台执行的是任务。给三者各留一个编号。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 创建一个空知识库 | `knowledgeBases.create(request)` | 把现有库绑定到会话用 `bindKnowledgeBase`。绑定关系不会创建第二个库。 |
| 文件已收妥，后台稍后建索引 | `DocumentUploadReceipt(documentId, ingestJobId)` | 想回答“能否搜索”要看 `isSearchable`。上传回执只能证明系统接收了文件。 |
| 同一文档上传修订稿 | `addDocumentVersion(documentId, file)` | 原地覆盖且不保留历史才用 `replaceContent`。版本号让用户能追溯旧回答引用了哪份内容。 |
| 列出某篇文档的处理历史 | `listIngestJobs(documentId)` | 单次处理详情用 `requireIngestJob(jobId)`。一篇文档重试多次，文档号不能唯一指向某次任务。 |
| 撤销仍在跑的导入 | `requestIngestCancellation(jobId)` | 删除已经导入的文档用 `deleteDocument`。取消工作和移除成果的范围不同。 |
| 提交整库清理，立即返回任务号 | `requestKnowledgeBaseDeletion(knowledgeBaseId)` | 已确认向量、分块和原件全部清理才叫 `markDeletionCompleted`。避免前端提前宣称删除成功。 |
| 排查删除卡在哪一步 | `deletionStage = DELETING_VECTORS` | 任务是否失败看 `deletionStatus`。阶段解释在做什么，状态回答是否还在做。 |

**对照源码**　`requestDeletion` 发现已有删除任务会直接返回该任务。重复点击未必新建任务，所以 `createDeletionTask` 会比原名承诺更多。

源码入口　`RagDocumentUploadService.upload` L149 · `RagDocumentManagementService.cancelTask` L177 · `RagKnowledgeBaseDeletionService.requestDeletion` L111

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-rag-ingest"></a>
### A10 · 文档解析、分块、向量化与索引切换

**rag · 入库**　从一份文件到可检索的内容，每一步的产物都不同。用产物来划分步骤，故障才能定位到具体环节。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 从 `PDF` 提取正文和页码 | `parseDocument(sourceFile)` | 只有读取字节时叫 `readBytes`。解析要理解格式，可能因为页结构异常而失败。 |
| 按段落生成带来源位置的片段 | `splitIntoChunks(parsedDocument)` | 按提交条数把多个片段分组用 `partitionBatches`。分块会影响回答质量，分批影响吞吐。 |
| 控制片段长度与相邻重叠 | `chunkSizeTokens` / `overlapTokens` | 按字符计数就用 `chunkSizeChars`。中文字符数与模型计费单位不能直接互换。 |
| 把一批片段转换成向量 | `embedChunks(chunks)` | 将已有向量写入检索库用 `upsertVectors`。重新写入不一定需要重新调用模型。 |
| 校验候选索引后才切到新版本 | `verifyAndActivate(indexVersion)` | 只检查条数时用 `verifyChunkCount`。切换会改变线上查询结果，不能藏在 `check` 里。 |
| 失败后从已完成的批次继续 | `resumeIngest(jobId, checkpoint)` | 丢弃进度从头重建用 `rebuildIndex`。恢复点决定是否会重复处理已经完成的批次。 |
| 工作进程定时报告还活着 | `lastHeartbeatAt` | 只有到期会失去处理权才另设 `leaseExpiresAt`。最近活跃时间本身不能证明仍拥有任务。 |

**对照源码**　`verifyAndActivate` 先核对向量与分块数量，再比对向量点编号、分块编号及内容摘要，最后才激活版本。缩成 `verify` 会隐藏最后一次写操作。

源码入口　`RagIngestWorker.execute` L154 · `RagIngestWorker.indexBatches` L503 · `RagIngestWorker.verifyAndActivate` L227

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-rag-query"></a>
### A11 · 检索范围、证据、配额与引用

**rag · 检索**　用户允许查哪些库、模型本次实际查了哪些库、回答最终引用了哪些片段，分别留名。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 保存会话的知识库选择方式 | `SessionRagMode.OFF` / `AUTO` / `MANUAL` | 标明本次检索由谁触发用 `RagInvocationMode.AUTO_CONTEXT` 或 `AGENT_TOOL`。手选知识库仍可由系统自动检索。 |
| 确定本次运行使用的配置 | `resolveRunSnapshot(sessionId)` | 每次都读最新设置用 `loadCurrentSettings`。只有本次运行会固定复用这份结果，才值得叫快照。 |
| 权限与所选范围取交集 | `accessibleKnowledgeBaseIds` | 用户勾选的是 `selectedKnowledgeBaseIds`。无权访问的选项不能直接拿去查询。 |
| 从向量库取一批候选片段 | `retrieveCandidates(query, limit)` | 按相关度重新排列用 `rerankCandidates`。多取候选与改变排序是两种优化。 |
| 限制候选数与实际进入提示词的数量 | `candidateLimit` / `maxEvidenceChunks` | 限制上下文总长度用 `evidenceTokenBudget`。五条超长片段也可能超过预算。 |
| 一次工具调用前占用检索额度 | `reserveRetrievalSlot(runId)` | 只看余额用 `remainingRetrievalCalls`。预占会改变下一次能否调用，不能藏在布尔检查里。 |
| 保存某次调用找到的证据 | `recordEvidence(invocationId, chunks)` | 汇总整轮证据用 `listRunEvidence(runId)`。一次运行里可能有多次工具调用。 |
| 确认引用编号都在证据集合中 | `validateCitationIds(answer, evidence)` | 判断原文能否支持结论用 `assessClaimSupport`。编号能对上，仍可能引用错了内容。 |

**对照源码**　`validate` 接收回答和证据集合，并据此整理可引用的来源。这里要保留 `Citation` 这个范围，避免让人以为 `validateAnswer` 已检查整篇回答的事实真伪。

源码入口　`SessionRagSettingService.resolveRunSnapshot` L122 · `RagRetrievalService.retrieve` L135 · `RagAnswerCitationValidator.validate` L62

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-tool"></a>
### A12 · 工具目录、权限、审批与调用网关

**tool · 工具治理**　能看到、能申请、已批准、真正执行过，这四件事可以发生在不同时间。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 列出可展示给当前人的工具 | `listVisibleTools(actor)` | 可直接执行的集合用 `listExecutableTools`。一个工具可以可见但仍需审批。 |
| 把模型提供的名称对应到已注册工具 | `resolveTool(toolName, registry)` | 只核对是否存在用 `containsTool`。解析还要拿到具体定义，可能处理别名冲突。 |
| 判断 `Agent` 获授了哪种权限 | `resolveToolPermission(agentId, toolId)` | 判定这次具体参数能否执行用 `authorizeInvocation`。获准读文件不代表能删除文件。 |
| 提交审批并返回申请号 | `requestToolApproval(invocation)` | 等待审批人的决定用 `awaitDecision(approvalId)`。调用者要知道是否会占着线程等待。 |
| 审批人选择同意或拒绝 | `decideApproval(approvalId, decision)` | 若接口只允许同意，用 `approve`。把拒绝也传给 `approve` 会写出难懂的调用。 |
| 只允许一个执行者领取这次授权 | `claimDispatchAuthorization(invocationId)` | 只验证签名用 `verifyAuthorization`。领取可能使第二次请求无法再使用同一份授权。 |
| 网关对外提供统一调用入口 | `toolGateway.invoke(request)` | 向远端发送协议报文才是 `mcpClient.callTool`。网关还要协调授权与执行结果，不能用一种协议给整个入口命名。 |
| 重复请求直接返回已有结果 | `findPriorInvocationResult(invocationId)` | 确实重新执行才用 `retryInvocation`。复用旧结果与再次产生副作用必须分清。 |

**对照源码**　`invoke` 会先做策略判断，再领取本次调用权。重复请求进入 `duplicateResult` 时，可能取回原结果、原失败信息，也可能得到“结果未知”。三种情况都没有重做外部操作。

源码入口　`ToolResolver.resolve` L58 · `ToolApprovalService.decide` L65 · `ToolGateway.invoke` L195

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-skills"></a>
### A13 · 技能包、版本发布与 MCP 接入

**tool · skills · mcp**　目录里的一项技能、它的一个版本、存放内容的压缩包和提供工具的远程服务都有自己的生命周期。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 上传技能压缩包 | `uploadSkillPackage(file)` | 登记技能名称和说明用 `createSkill`。包可先上传，再关联到某一版技能。 |
| 读取技能说明并解析成字段 | `parseSkillManifest(markdown)` | 若只返回原始文本文档则用 `readSkillMd`。解析后的字段对象与原文不能混用。 |
| 基于现有技能新增草稿版 | `createSkillVersion(skillId, packageId)` | 使这一版对用户可用用 `publishSkillVersion`。上传新版本不应悄悄替换线上版本。 |
| 暂时禁止调用技能 | `disableSkill(skillId)` | 永久移除且满足删除条件才用 `deleteSkill`。停用通常保留配置和历史记录。 |
| 验证 `MCP` 服务地址可用 | `testMcpConnection(endpoint)` | 只在本地检查地址格式用 `validateEndpoint`。后者无法证明远端能响应。 |
| 拉取远端声明的工具和参数 | `listToolSchemas(serverId)` | 立刻同步到本地目录用 `syncToolCatalog`。列出来给人看无需修改本地状态。 |
| 调用服务端的一项工具 | `mcpClient.callTool(name, arguments)` | 如果只是把本地定义转换成模型可读结构，用 `toToolDeclaration`。转换格式不能触发真实业务。 |

**对照源码**　`publishSkill` 同时用到技能编号和版本，还要检查操作者权限。版本是这里真正需要选定的对象。若参数和接收者已经表达清楚，保留 `publishSkill` 就够了。

源码入口　`ToolPublishService.uploadSkillPackage` L78 · `ToolPublishService.publishSkill` L189 · `McpProtocolClientSupport.listToolsSchema` L65

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-workflow"></a>
### A14 · 画布、草稿、发布与图编译

**workflow · 设计态**　画布是作者正在编辑的图。运行计划是执行者能读懂的指令。同一张图可以有多个已发布版本。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 用户在画布上拖动节点 | `updateNodePosition(nodeId, position)` | 改变前后依赖用 `connectNodes(sourceId, targetId)`。移动坐标不应改变业务顺序。 |
| 保留未完成的编辑 | `saveDraft(workflowId, draft)` | 使新调用开始使用该版本用 `publishWorkflow`。用户点保存时可能还有悬空连线。 |
| 检查连线和入口是否合法 | `validateGraph(graph)` | 将有效图转换成可执行计划用 `compileExecutionPlan`。编译要交出新产物，校验只回答问题在哪里。 |
| 根据入口与依赖生成有向无环图计划 | `compileDag(graph)` | 允许回路时用 `compileWorkflow` 并单列循环语义。`Dag` 承诺无环，不能含糊。 |
| 查看节点可以使用的模型和工具 | `listNodeOptions(nodeType)` | 返回已选配置用 `loadNodeConfig`。候选集合包含尚未启用的选项。 |
| 运行时加载指定发布版本 | `loadPublishedVersion(workflowId, version)` | 始终跟随最新版用 `loadLatestPublishedVersion`。重跑历史流程时这两者可能得到不同答案。 |
| 区分节点定义与本次执行 | `nodeId` / `nodeRunId` / `attemptNumber` | 一个节点可能在不同运行中执行多次。只用 `nodeId` 查日志会把多个尝试拼到一起。 |

**对照源码**　`publishWorkflow` 先确认可写，再取最新草稿。若改成 `publishVersion(versionId)`，调用者会以为能任意指定历史版本，超出了现有入口的能力。

源码入口　`WorkflowDomainService.saveDraft` L127 · `WorkflowDomainService.publishWorkflow` L163 · `WorkflowRuntimeCompiler.compile` L56

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-routing"></a>
### A15 · 工作流执行、分支与断线补读

**workflow · 运行态**　“下一步去哪儿”“谁执行”“客户端看到了哪里”是三个问题，分开后才知道断线要从哪里继续。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 根据本轮输出选一条边 | `chooseNextEdge(node, output)` | 返回所有满足条件的并行分支用 `selectOutgoingEdges`。单数会让人误删其他分支。 |
| 登记模型提出的跳转意图 | `recordRouteIntent(nodeRunId, target)` | 工作流已经切换才写 `NodeTransitioned`。模型建议的目标还可能被规则否决。 |
| 消费一条尚未使用的跳转意图 | `consumeRouteIntent(intentId)` | 仅供调试浏览用 `findRouteIntent`。消费会改变下一次能否再次取用。 |
| 找出前置任务已完成的节点 | `listReadyNodes(plan, completedNodeIds)` | 把节点提交给执行器用 `submitReadyNodes`。列举动作不应导致同一节点执行两次。 |
| 只执行节点一次 | `runDagNodeOnce(nodeRun)` | 包含多次失败重试用 `runNodeWithRetry`。一次尝试的时间与整个重试周期的时间应分别计量。 |
| 断线后从最后收到的序号继续读 | `listEventsAfter(runId, lastSeenSequence)` | 把过去事件重新应用来重建状态才用 `replayEvents`。补发给浏览器无需重跑模型。 |
| 发现已有终态事件 | `hasTerminalEvent(runId)` | 单独判断业务成功用 `hasSucceeded`。取消、失败也可能有终态事件。 |

**对照源码**　`queryAfter` 使用运行号、事件序号和条数上限查已有事件。它只读一页，命名为 `resumeWorkflow` 会让人误以为重新启动了工作流。

源码入口　`IntelligentWorkflowRouter.decide` L30 · `ChatService.runDagNodeOnce` L1588 · `WorkflowEventRepository.queryAfter` L64

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-orchestration"></a>
### A16 · 多 Agent 委派、等待与汇总

**orchestration**　主任务发出委派，子任务独立运行，结果回来后主任务才有条件继续。读名字要知道动作落在哪一方。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 向子 `Agent` 派一项调查任务 | `delegateTask(parentRunId, assignment)` | 只把任务送入队列用 `enqueueTask`。委派还要明确结果回到哪一个父任务。 |
| 展示本轮下发的子任务 | `listChildTasks(parentRunId)` | 读取某个子任务的结果用 `findTaskResult(taskId)`。列表页面可能只需要状态。 |
| 所有子任务都已结束 | `allChildrenFinished` | 要求每个都成功用 `allChildrenSucceeded`。部分失败是否允许汇总留给业务规则决定。 |
| 父任务暂时等子任务返回 | `WAITING_FOR_CHILDREN` | 子任务已结束、正在组织回复用 `SUMMARIZING`。两种等待对应不同的排查方向。 |
| 仅在父任务仍等待时写入汇总草稿 | `saveSummaryDraftIfWaiting(parentRunId, draft)` | 无条件覆盖草稿才叫 `replaceSummaryDraft`。迟到的结果不能覆盖用户后续编辑。 |
| 通知父 `Agent` 可以继续 | `requestParentResume(parentRunId)` | 实际接手并继续生成用 `resumeParentRun`。消息已发送并不保证父任务已经恢复。 |
| 取消本次委派中的未结束任务 | `cancelPendingChildren(parentRunId)` | 如果范围包括正在执行的任务，要改为 `requestCancellationForUnfinishedChildren`。`pending` 通常只覆盖尚未开始的任务。 |

**对照源码**　`completeAsDraftIfWaiting` 先检查是否仍在等汇总，再结束当前运行并交出草稿。若整体改叫 `saveDraft`，会漏掉“结束当前运行”这个副作用。表中的 `saveSummaryDraftIfWaiting` 仅指保存草稿这一步。

源码入口　`SubagentOrchestrationService.delegate` L35 · `ParentWaitAllFinalizationService.completeAsDraftIfWaiting` L26 · `ParentAgentResumeConsumer.consume` L64

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-schedule"></a>
### A17 · 定时计划、手动触发与执行记录

**schedule**　计划定义“以后何时做”，执行记录回答“这一次做得怎样”。一条计划能产生许多次执行。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 配置每周一早上九点执行 | `cronExpression` / `timeZoneId` | 只执行一次用 `scheduledAt`。重复规则离开时区就无法确定用户说的早上九点。 |
| 预览下一周的触发时间 | `previewFireTimes(schedule, range)` | 若会真实排队，用 `scheduleExecutions`。用户试填表达式不该发出任务。 |
| 暂停未来的定时触发 | `disableSchedule(scheduleId)` | 停止当前这一次用 `requestExecutionCancellation(executionId)`。暂停计划通常不影响已经派出的任务。 |
| 用户点击立即执行一次 | `triggerNow(scheduleId)` | 立即执行且等到结果返回才叫 `runAndWait`。能拿到执行号后，页面才方便跳转到对应详情。 |
| 定时扫描到期计划并交给执行者 | `dispatchDueSchedules(limit)` | 只查候选项时用 `listDueSchedules`。多实例部署时两个扫描器可能看见相同记录。 |
| 检查卡住的记录并按实际结果修正 | `reconcileExecutions()` | 只做差异报告用 `findExecutionMismatches`。修正会改状态，不能伪装成读操作。 |
| 区分计划时间、实际开始和结束 | `scheduledAt` / `startedAt` / `finishedAt` | 排队延迟用 `startDelayMs`，执行耗时用 `executionDurationMs`。合成一个耗时会定位错瓶颈。 |

**对照源码**　`triggerNow` 返回 `void`，触发不成功时还会尝试核对状态。不能依赖这个返回值取得最终运行结果，界面要另查执行记录。

源码入口　`ScheduleConfigurationService.preview` L106 · `ScheduleConfigurationService.triggerNow` L81 · `ScheduleReconciler.reconcileBatch` L35

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-usage"></a>
### A18 · 模型用量、成本与可观测性

**usage · dashboard · observability**　模型调用一次、聊天运行一次和用户一次会话的数量关系不同。看板上每个数都得能说清统计单位。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 记录一次模型返回的用量 | `recordModelUsage(invocationId, usage)` | 处理重复上报时若按调用号只记一次，可叫 `recordUsageIfAbsent`。仅在存储确实保证唯一时才作这个承诺。 |
| 估算下一次请求的输入量 | `estimatedInputTokens` | 供应商回报的计量值叫 `reportedInputTokens`。预估值不应直接当成账单。 |
| 统计一场会话的所有模型调用 | `summarizeSessionUsage(sessionId)` | 单次运行的汇总用 `summarizeRunUsage`。一个会话里可能有多轮重试和工具调用。 |
| 计算首段正文到达的等待时间 | `timeToFirstTextMs` | 首个网络事件用 `timeToFirstEventMs`。连接成功的心跳无法代表用户已经看见文字。 |
| 看板展示过去二十四小时内失败的运行数 | `failedRunCountLast24h` | 自然日统计用 `failedRunCountToday` 并指定时区。跨午夜时两个数字通常不同。 |
| 按链路编号检索一次运行的日志 | `findLogsByTraceId(traceId)` | 已知业务运行号就用 `findLogsByRunId`。一次业务运行可能跨越多条独立链路。 |
| 区分预估费用与最终扣款 | `estimatedCost` / `chargedAmount` | 货币单位用 `currency` 明示。折扣、免费额度和舍入都会让两个数不同。 |

**对照源码**　`summarizeSession` 的入参里还有 `runId`。复用方法前先确认是否限定了某一轮，避免把单轮用量标成整场会话的总量。

源码入口　`ModelUsageService.record` L29 · `ModelUsageService.summarizeSession` L56 · `GrafanaTraceLogQueryAdapter.query` L99

[返回场景索引](index.md#catalog) · [按词查](index.md#words)
