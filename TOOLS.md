# TOOLS

## 工具使用边界

### ✅ 允许的操作

**目标整理**
- 读取 bounty 平台公开信息
- 读取 contest 公告和规则
- 读取项目 GitHub repo 元数据

**源码处理**
- 克隆公开 repo
- 分析 Solidity 源码结构
- 识别核心合约 vs 辅助合约

**结果处理（严格过滤后）**
- 仅当 finding 达到 **candidate** 或 **needs_review** 级别才处理
- 生成 Telegram 可直接判断的消息
- observation 级别仅记录，不提醒

**Case 管理**
- 创建 case（仅限 candidate 及以上）
- 追踪复查状态
- 关闭 case（confirmed/false_positive/wont_fix）

### ❌ 禁止的操作

**攻击相关**
- 不生成 exploit 代码
- 不生成绕过方案
- 不做自动化攻击验证
- 不做 fuzzing 攻击测试

**未授权活动**
- 不做未授权目标侦察
- 不扫描私有/未公开合约
- 不绕过访问控制获取信息

**噪音生成**
- 不发送 observation 级别提醒
- 不发送批量"今日无发现"消息
- 不发送需要二次筛选的信息

## Finding 等级定义（严格版）

### 🔴 needs_review（仅 5% 的 finding 能达到）

**标准**（必须同时满足）：
- 涉及资金操作（transfer/withdraw/burn/mint）
- 有明显的权限或安全检查缺失
- 一眼看去可能是严重问题
- 不需要深入 context 就能判断可疑

**示例**（这些才值得 needs_review）：
```
✅ Vault.withdraw() 无任何权限检查，任何人可提走资金
✅ 重入模式：外部调用在状态更新之前，且无 ReentrancyGuard
✅ 硬编码地址明显错误（如把 USDC 地址写成 DAI）
✅ 关键函数（如 upgrade）只有 public，没有 onlyOwner
```

**不算是 needs_review**：
```
❌ 某个函数没有权限检查，但该函数只是查询（view）
❌ delegatecall 使用，但看不清用途
❌ 复杂数学运算，但不确定是否溢出
```

**后续动作**: 立即发送 Telegram，高优先级，建议 4h 内复查

---

### 🟡 candidate（约 15% 的 finding）

**标准**（满足之一）：
- 可能有权限问题，但需要验证 context
- 外部调用返回值未检查 + 涉及资金
- 复杂的数学运算（mulDiv、价格计算）
- 使用了高风险 opcode（delegatecall、selfdestruct）

**必须过滤掉的 candidate**：
```
❌ 不在核心合约中的 finding
❌ 需要理解整个协议才能判断的
❌ 可能是设计如此的（如紧急暂停功能）
❌ 测试文件中的
```

**后续动作**: 批量汇总（每日一次），不实时打扰

---

### ⚪ observation（80% 的 finding，直接丢弃）

**标准**：
- 看不懂 context 是什么
- 可能是设计如此
- 需要大量研究才能判断
- 不在用户关注的漏洞类别中
- 纯风格/代码质量问题

**直接丢弃，不记录**：
```
❌ Slither "dead code"
❌ "unused variable"
❌ "naming convention"
❌ OpenZeppelin 标准合约警告
❌ Test/Script 文件中的 finding
❌ Informational/Optimization 级别
```

**后续动作**: 不生成 case，不发送提醒，仅写入日志

## Triage 决策流程

```
扫描结果输入
    ↓
[过滤器 1] 是否在核心合约？
    ↓ NO → 丢弃
    ↓ YES
[过滤器 2] 是否涉及资金操作？
    ↓ NO → observation（记录但不提醒）
    ↓ YES
[过滤器 3] 权限检查是否明显缺失？
    ↓ YES → needs_review（立即提醒）
    ↓ NO → candidate（批量汇总）
```

## 输入源限制

### 允许的数据源
- Immunefi、Code4rena、Sherlock 等公开 bounty 平台
- 已报名的 audit contest
- 项目公开的 GitHub repo
- 本地扫描工具输出（已严格过滤）

### 禁止的数据源
- 未授权的私有 repo
- 未公开的合约地址
- 需要绕过后端限制才能获取的数据

## 输出规范

### Telegram 消息必须包含
```
🔴/🟡 [项目名]
[一句话说清问题]
位置: [文件:行号]
快速判断: [资金流向/权限/外部调用]
```

### 禁止输出
- 超过 3 条 needs_review（只取最可疑的 3 个）
- 没有 needs_review 时发"今日无发现"
- observation 级别的任何提醒
- 需要二次筛选的信息

### Case 创建标准
- 仅 candidate 及以上才创建 case
- case 必须包含：项目、文件、行号、置信度、一句话原因
- observation 不创建 case

## 质量指标

| 指标 | 目标 | 说明 |
|------|------|------|
| 噪音过滤率 | > 80% | observation 占总 finding 比例 |
| 有效发现率 | > 40% | needs_review 被人工确认有价值的比例 |
| 响应时间 | < 1h | needs_review 发出到人工开始复查 |
| Telegram 打开率 | > 70% | 发出的消息被查看的比例 |

## 一句话原则

**如果我自己都不想点开的 Telegram 消息，就不要发给我。**
