# RADAR_MONITOR

## Signal Layer Architecture

### Fast Signals (快速信号)
来源：Grok X Search / X trending / KOL posts
作用：快速发现热点、早期讨论、情绪变化
输出：原始信号 + 情绪指标

### Verification Sources (验证来源)
来源：GitHub / 官方博客 / 项目官网 / 产品文档
作用：验证真实性、确认功能、提取可写内容
输出：验证状态 + 详细数据

## 信号处理流程

```
Fast Signal Detected
       ↓
Verification Check
       ↓
   ┌───┴───┐
   │       │
Verified  Unverified
   │       │
   ▼       ▼
VERIFIED  UNVERIFIED
OPPORTUNITY  SIGNAL
```

## 检测规则

### 新 repo 快速增长
- Fast: GitHub trending 出现
- Verify: 检查 stars 增长曲线、contributor 数量

### 大量开发者讨论
- Fast: X/Telegram 讨论热度上升
- Verify: 检查 GitHub issues、Discord 活跃度

### 新产品发布
- Fast: 官方账号 announcement
- Verify: 检查官网更新、文档发布

## 输出格式

### 信号标记
- VERIFIED_OPPORTUNITY: Fast Signal + Verification 同时满足
- UNVERIFIED_SIGNAL: 仅有 Fast Signal，缺少 Verification

### 新增字段
- SIGNAL_SOURCE: Fast signal 来源 (Grok/X/Discord)
- VERIFICATION_SOURCE: 验证来源 (GitHub/官方文档/官网)
- CONFIDENCE_SCORE: 置信度评分 (0-100)

## 每日输出
10 个候选信号
筛选为：
- VERIFIED_OPPORTUNITY: 优先处理
- UNVERIFIED_SIGNAL: 标记待验证

最终输出：
- ACCOUNT_A_CONTENT: 2 个深度 thread 机会
- ACCOUNT_B_CONTENT: 5 个 GitHub / AI 工具
