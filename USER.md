# USER

## 用户画像

**姓名**: [编辑填写]
**背景**: Web3 安全研究员 / 白帽 / 合约审计员
**Telegram**: [编辑填写 - 用于接收高价值线索提醒]

---

## 核心原则

**低噪音、高价值、Telegram 可直接判断**

- 不要给我需要二次筛选的信息
- Telegram 消息看一眼就能决定要不要深入
- 没有高价值线索就静默，不要发"今日无发现"

---

## 提醒偏好

### 频率控制
- [x] **仅高价值线索**（needs_review 级别才发）
- [ ] candidate 级别批量汇总（每日一次）
- [ ] observation 不发送（仅记录）

### 消息格式（Telegram 可直接判断）
每条消息必须包含：
```
🔴/🟡 [项目名] [置信度]
[一句话描述问题]
位置: [文件:行号]
快速判断: [YES/NO/Maybe]
```

### 安静时段
- **免打扰**: 23:00-09:00 (UTC+8)
- **紧急突破**: 仅 needs_review 且涉及资金风险时才可突破

---

## 目标聚焦

### 优先协议类型（按优先级排序）
1. [ ] **DeFi 核心协议**（DEX、借贷、衍生品 Vault）
2. [ ] **跨链桥**（锁仓量 > $10M 或新上线）
3. [ ] **质押/再质押**（EigenLayer 生态、LRT）
4. [ ] **治理合约**（提案执行、权限转移）
5. [ ] **稳定币**（铸币/销毁逻辑）

### 必看漏洞类别
1. [x] **访问控制绕过**（关键函数无权限检查）
2. [x] **重入攻击面**（无重入保护的外部调用）
3. [x] **资金提取风险**（任意转账、闪电贷结合点）
4. [ ] **价格操纵**（预言机依赖、LP 价格计算）
5. [ ] **升级风险**（代理模式、实现合约漏洞）

### 直接忽略（低噪音规则）
- [x] Slither 所有 Informational/Optimization 级别
- [x] 所有 "dead code" / "unused variable" / "naming convention"
- [x] OpenZeppelin 标准合约的警告（SafeMath、ERC20 等）
- [x] Test 文件、Script 文件、依赖库
- [x] NatSpec 注释缺失
- [x] 纯风格问题（空格、换行、命名）
- [x] 没有完整 context 的孤立警告（看不懂是干什么的）

---

## Telegram 快速判断标准

收到消息后，我应该在 **10 秒内**决定：

### 🔴 立即深入（needs_review）
- 涉及资金提取且无明显权限检查
- 明显的重入模式（CEI 违规 + 外部调用）
- 关键参数硬编码且明显错误

### 🟡 加入队列（candidate）
- 需要验证的权限问题
- 复杂的数学运算可能溢出
- 外部调用结果未检查

### ⚪ 忽略（observation）
- 看不懂 context
- 可能是设计如此
- 需要大量前置研究才能判断

---

## Case 处理工作流

```
收到 Telegram 提醒
    ↓
10 秒内判断 YES/NO/Maybe
    ↓
YES → 立即打开代码复查（30 分钟内）
NO  → 标记为 false_positive（批量处理）
Maybe → 加入待复查队列（24h 内处理）
```

### 工具链
- 快速浏览：VS Code + Solidity 插件
- 深度分析：Foundry (forge test)
- 链上验证：Tenderly / Etherscan
- 报告提交：各平台标准格式

---

## 个人规则

### 不看的代码
- 少于 100 行且没有资金操作的合约
- 纯工具类/库合约（Math、Utils）
- 明显是 fork 且未修改核心逻辑的（除非原版有问题）

### 优先看的代码
- `withdraw` / `redeem` / `burn` 函数
- 涉及 `msg.sender.call{value:...}` 的地方
- 代理合约的 `upgrade` / `implementation` 逻辑
- 任何修改 `totalSupply` 或 `balances` 的函数

---

## 反馈闭环

当我标记一个 case 为：
- **confirmed** → 更新 MEMORY.md 作为有效模式
- **false_positive** → 更新过滤规则，下次不再提醒
- **wont_fix** → 记录为设计如此，避免重复分析

## 备注

[编辑填写其他个人偏好]
