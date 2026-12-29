<a id="part-c"></a>
## C · 跨行业场景 · 把同一套判断带到下一个项目

以下是可迁移到其他项目的业务示例。每一行都以左侧条件为前提，具体状态与时机由该系统的产品规则和外部协议决定。

<a id="scene-order"></a>
### C01 · 购物车、报价、下单与关单

**电商 · 交易**　加入购物车只是表达意向，报价可能过期，下单才产生需要跟踪的订单。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 再次点击同款商品的加号 | `increaseItemQuantity(itemId, quantityDelta)` | 直接把数量改到三件用 `setItemQuantity(itemId, 3)`。重发一次“增加三件”和“设为三件”结果不同。 |
| 结算页试算优惠与运费 | `quoteOrder(cart, address)` | 真正创建待支付订单用 `placeOrder`。用户反复刷新报价不应产生多张订单。 |
| 报价只在十五分钟内有效 | `quoteExpiresAt` | 订单的付款截止时间另叫 `paymentDueAt`。报价失效不意味着已经下单的用户逾期。 |
| 后台代客下单 | `operatorId` / `buyerId` / `recipientId` | 付款人另用 `payerId`。客服、买家、收件人和代付者都可能是不同的人。 |
| 用户取消未支付订单 | `cancelOrder(orderId)` | 超过付款时限自动关单用 `closeExpiredOrder`。责任归属不同，事后解释和统计也不同。 |
| 展示订单进度 | `orderStatus` / `paymentStatus` / `fulfillmentStatus` | 已付款但只发出部分商品时，一个 `SUCCESS` 无法告诉客服还缺哪一步。 |

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-payment"></a>
### C02 · 支付、扣款、退款与对账

**交易 · 资金**　支付渠道受理了请求、银行卡已扣款、商户已经入账，可能来自三份不同的记录。名字只承诺已证实的那一步。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 发起支付并返回收银台链接 | `createPaymentSession(orderId)` | 确认已收到款项才用 `markPaymentSucceeded`。创建链接后用户仍可能直接关闭页面。 |
| 先取得授权，稍后再扣款 | `authorizePayment(amount)` | 按授权实际扣款用 `capturePayment`。只适用于渠道确实区分授权与扣款的场景。 |
| 记录支付渠道的交易编号 | `providerTransactionId` | 业务侧支付单用 `paymentId`，订单用 `orderId`。同一张订单可能换渠道支付多次。 |
| 商家同意退款，渠道尚未处理 | `REFUND_APPROVED` | 收到渠道受理回执用 `REFUND_SUBMITTED`。内部审批记录不能证明外部资金已退回。 |
| 区分部分退款和累计退款 | `refundAmount` / `totalRefundedAmount` | 尚可退款的金额用 `refundableAmount`。不能把历史累计数再退一次。 |
| 用人民币分记录一笔金额 | `amountFen` | 支持多币种时用 `amountMinorUnits` 和 `currency`。不要默认所有币种把一元分成同样多的小单位。 |
| 对比渠道账单和本地支付单 | `findSettlementDifferences(statement)` | 自动调整本地账的动作单独叫 `applySettlementAdjustments`。财务人员需要先看差异再决定是否入账。 |

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-inventory"></a>
### C03 · 库存、发货、签收与退货

**零售 · 仓储物流**　仓里有多少、还能卖多少、快递拿走多少、客户实际收到多少，都可以不同。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 显示商品还可卖几件 | `availableToSellQuantity` | 盘点实物用 `onHandQuantity`。已有订单预占后，实物还在仓里但不能继续卖。 |
| 下单后临时为买家留货 | `reserveStock(skuId, quantity)` | 出库扣减实物用 `deductOnHandStock`。留货时就扣实物，出库时可能再扣一次。 |
| 未付款订单到期归还预占 | `releaseReservation(reservationId)` | 收到退货验收合格后用 `restockReturnedItems`。释放占用没有新实物入库。 |
| 仓库生成运单 | `createShippingLabel(shipmentId)` | 承运商确认收件后才标记 `PICKED_UP`。只生成单号不能证明包裹已离仓。 |
| 同一订单拆成两个包裹 | `orderId` / `shipmentId` / `trackingNumber` | 客户查件使用承运商单号。订单号并不能唯一对应到一次发运。 |
| 买家提交退货申请 | `requestReturn(orderLineId, quantity)` | 仓库实际收到退件用 `receiveReturn`。退款另有资金状态，不能从收到包裹直接推导。 |

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-coupon"></a>
### C04 · 优惠券、活动资格与积分

**营销 · 权益**　活动规则面向所有人，具体发到某个用户手里的券才有领取、占用和使用记录。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 定义满一百减二十的规则 | `CouponTemplate` | 发到用户账户的一张券用 `IssuedCoupon`。同一模板能发出多张使用状态不同的券。 |
| 判断当前人是否满足领取条件 | `isEligibleToClaim(user, campaign)` | 真正扣减库存并发券用 `claimCoupon`。看一眼活动页不该消耗领取次数。 |
| 结算时展示可优惠金额 | `previewDiscount(cart, coupon)` | 把优惠写入订单用 `applyDiscount`。试算可能随购物车变化多次。 |
| 付款期间暂时占住一张券 | `reserveCoupon(couponId, orderId)` | 真正核销用 `redeemCoupon`。失败后可释放的占用不能提前统计成核销。 |
| 每日限领与活动总限领 | `dailyClaimLimit` / `campaignClaimLimit` | 每人总限额再注明 `perUser`。全场一百张和每人一百张会让活动成本相差很远。 |
| 购买获得积分，退货后冲销 | `creditPoints` / `reversePointsCredit` | 兑换商品消耗积分用 `spendPoints`。冲销必须能追溯原发放记录，消费则有新的兑换对象。 |

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-subscription"></a>
### C05 · 订阅、续费、试用与访问权

**SaaS · 会员**　用户关掉自动续费，今天仍可能是会员。把合同、付款和能否使用产品分开。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 开通试用，七天后结束 | `startTrial(accountId)` / `trialEndsAt` | 开始按周期计费用 `startPaidSubscription`。试用期内可能已经有访问权但无账单。 |
| 用户不想下月再扣款 | `disableAutoRenewal(subscriptionId)` | 立即终止订阅用 `terminateSubscription`。把两者都叫 `cancel` 会使客服说不清今天还能否用。 |
| 约定本周期末终止 | `cancelAtPeriodEnd` | 已经执行终止用 `endedAt`。一个是未来安排，一个是已经发生的时间。 |
| 判断是否允许使用高级模型 | `canUsePremiumModel(account)` | 套餐是否包含此功能用 `planIncludesPremiumModel`。试用、额外授权或用量限制也可能影响最终结果。 |
| 管理员赠送三十天访问权 | `grantAccessUntil(userId, expiresAt)` | 延长已有有效期三十天用 `extendAccessByDays`。基于今天还是原到期日计算，会影响老用户剩余权益。 |
| 扣款失败进入宽限期 | `gracePeriodEndsAt` | 下一次尝试扣款用 `nextChargeAttemptAt`。系统可能在宽限期内重试多次。 |

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-approval"></a>
### C06 · 请假、审批、转交与抄送

**协作 · 审批**　申请人、当前审批人、实际操作人和抄送人可能不同。读名字就应该知道谁有权推动下一步。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 员工先保存一张请假草稿 | `saveLeaveDraft(draft)` | 进入正式审批用 `submitLeaveRequest`。保存时不能提前通知主管。 |
| 主管通过自己这一步 | `approveStep(stepId, reviewerId)` | 最后一关结束后才用 `approveLeaveRequest`。中间一步通过不能直接扣减假期余额。 |
| 申请人主动收回申请 | `withdrawRequest(requestId)` | 审批人不同意用 `rejectRequest`，要求补材料用 `returnForRevision`。后续还能否编辑重提取决于动作。 |
| 调换后续负责处理的人 | `reassignReviewer(stepId, newReviewerId)` | 临时代原审批人操作用 `approveOnBehalfOf`。代理不一定改变后续责任人。 |
| 只通知财务查看结果 | `notifyObservers(requestId)` | 需要财务决定下一步才用 `requestFinanceApproval`。抄送人不应阻塞流程。 |
| 汇总请假时长 | `leaveHours` / `workingDays` | 按自然日统计用 `calendarDays`。跨周末的申请里这几个数字可能都不同。 |

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-booking"></a>
### C07 · 预约、占位、候补与时区

**会议室 · 出行**　查询空位到完成预约之间，其他人也可能操作同一个时段。名字要让人看出哪一步开始有保障。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 查看明天还有哪些空档 | `listAvailableSlots(resourceId, date)` | 保证暂时留位用 `holdSlot`。查询结果可能随时变化，不能直接作为预约凭证。 |
| 为正在付款的用户保留十分钟 | `holdExpiresAt` | 预约本身的开始时间用 `startsAt`。保留到期时，活动可能还远没有开始。 |
| 确认占位并生成正式预约 | `confirmBooking(holdId)` | 仅表示已收到请求用 `BOOKING_REQUESTED`。仍需人工审核时不能显示已确认。 |
| 预约已满，加入候补队列 | `joinWaitlist(slotId, userId)` | 有人退订后取得名额用 `promoteFromWaitlist`。排上队与拿到票是两个结果。 |
| 用户改到另一个时间 | `rescheduleBooking(bookingId, newSlotId)` | 只更改提醒时间用 `rescheduleReminder`。提醒变了不应释放原来占用的时段。 |
| 纽约和上海都要显示同一场会议 | `startsAt` / `displayTimeZoneId` | 每周按主办方当地时间重复时另存 `localStartTime` 和 `scheduleTimeZoneId`。显示时区不能反过来改变重复规则。 |

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-notification"></a>
### C08 · 站内信、短信、邮件与推送

**消息 · 通知**　业务方关心对方有没有收到，技术方往往只能证明交给了渠道。按手头拿到的回执命名。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 创建站内通知但暂不外发 | `createNotification(message)` | 提交渠道发送用 `enqueueDelivery`。消息可以只保存在站内，也可以发到多个渠道。 |
| 服务商接收了短信请求 | `acceptedByProviderAt` | 取得可靠送达回执后再记录 `deliveredAt`。没有回执的渠道保留未知即可。 |
| 用户主动标记已读 | `markAsRead(notificationId)` | 系统只记录用户打开通知页用 `recordView`。打开列表无法证明每条都读过。 |
| 按业务事件防止重复提醒 | `notificationDedupKey` | 定位某一次发送用 `deliveryAttemptId`。相同提醒重试时应能区分每次投递。 |
| 停止一次失败后的继续重发 | `stopDeliveryRetries(deliveryId)` | 用户以后不接收营销消息用 `unsubscribeFromMarketing`。停一条与停一类影响范围不同。 |
| 同一消息向多个渠道发送 | `recipientId` / `channel` / `destination` | `destination` 对邮件是邮箱，对推送可能是设备地址。不要用 `userId` 指代所有去向。 |

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-import"></a>
### C09 · 批量导入、导出与报表

**数据运营 · 文件**　让用户知道是在预览、已提交，还是数据真的改了。批量任务还要明确局部失败如何计数。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 上传表格后先显示错误位置 | `validateImportRows(file)` | 生成预计新增和覆盖的清单用 `previewImport`。两者都不应把业务数据写进正式表。 |
| 指定发现重复编号时怎么办 | `DuplicatePolicy.SKIP` / `REPLACE` / `FAIL` | 只更新指定非空字段可用 `MERGE` 并写清空值含义。一个 `overwrite` 开关无法表达四种行为。 |
| 展示导入的部分成功 | `insertedRowCount` / `updatedRowCount` / `skippedRowCount` / `failedRowCount` | 若一次事务整体撤销，成功解析的行只能叫 `parsedRowCount`。不能把已回滚行算成入库成功。 |
| 提示第几行哪个字段有问题 | `sourceRowNumber` / `fieldName` / `errorCode` | 程序内部数组下标用 `rowIndex`。用户需要能直接在原表定位，还要考虑标题行。 |
| 下载本页勾选的记录 | `exportSelectedRows(selectedIds)` | 导出当前筛选的全部记录用 `exportMatchingRows(filter)`。翻页和勾选范围不能混用。 |
| 生成文件后提供限时下载 | `downloadUrlExpiresAt` | 文件本身的清理时间用 `deleteAfter`。下载链接到期不代表存储已删除。 |

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

<a id="scene-content"></a>
### C10 · 内容编辑、审核、发布与下架

**内容平台 · 版本**　作者当前编辑的稿件、审核人看到的版本和读者访问的版本可能同时存在。把操作绑定到正确的版本。

| 你遇到的场景 | 这个条件下首选 | 什么时候换名字，为什么 |
|---|---|---|
| 编辑一个已上线文章的新草稿 | `createDraftFromVersion(articleId, versionId)` | 修改线上版本用 `updatePublishedContent`。草稿还没审核，不应直接影响访客。 |
| 把特定版本交给审核人 | `submitRevisionForReview(revisionId)` | 通过审核用 `approveRevision`。只传文章号可能让审核人误批后来的修改。 |
| 审核通过后排到明天发布 | `scheduledPublishAt` | 真正对访客可见的时间用 `publishedAt`。排期后还可能撤回。 |
| 在首页隐藏文章但保留外链 | `removeFromHomepage(articleId)` | 阻止公开访问用 `unpublishArticle`。撤掉推荐位不等于内容已经下架。 |
| 把历史版本重新设为线上版本 | `restorePublishedVersion(versionId)` | 仅展示过去内容用 `previewVersion`。浏览记录不应改变当前访客看到的正文。 |
| 允许日后恢复的移除 | `moveToTrash(articleId)` | 彻底删除原文及指定关联数据用 `purgeArticle`。不可恢复的动作要在调用处显眼。 |

[返回场景索引](index.md#catalog) · [按词查](index.md#words)

---
