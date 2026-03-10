# CREATOR_RADAR_V2

## Output Structure

### DAILY_CREATOR_RADAR_V2

#### HOT_SIGNAL
热点说明
SIGNAL_SOURCE: [Grok X / X trending / Telegram / Discord]
VERIFICATION_SOURCE: [GitHub / 官方博客 / 项目官网 / 产品文档]
CONFIDENCE_SCORE: [0-100]
SIGNAL_STATUS: [VERIFIED_OPPORTUNITY / UNVERIFIED_SIGNAL]

#### CONTENT_THREAD (ACCOUNT_A)
thread hook
thread structure
SIGNAL_SOURCE: 发现来源
VERIFICATION_SOURCE: 验证来源
CONFIDENCE_SCORE: 内容可信度评分

#### GITHUB_RADAR (ACCOUNT_B)
repo name
repo link
tool summary
SIGNAL_SOURCE: 发现来源
VERIFICATION_SOURCE: GitHub 验证
CONFIDENCE_SCORE: 项目质量评分

## Signal Status Rules

### VERIFIED_OPPORTUNITY
条件：Fast Signal + Verification 同时满足
- X 上大量讨论 + GitHub 活跃
- KOL 推荐 + 官方文档确认
- Telegram 热度 + 产品功能验证

### UNVERIFIED_SIGNAL
条件：仅有 Fast Signal，缺少 Verification
- X 上有讨论但 GitHub 不活跃
- 消息传播但官网未更新
- 情绪高涨但缺乏实质内容

## Confidence Score 计算

| 因素 | 权重 |
|------|------|
| Fast Signal 强度 | 30% |
| Verification 完整性 | 40% |
| 时间新鲜度 | 20% |
| 传播广度 | 10% |

## Daily Workflow

```
1. Fast Signal Scan
   ↓
2. Verification Check
   ↓
3. Signal Classification
   ├── VERIFIED_OPPORTUNITY → 优先处理
   └── UNVERIFIED_SIGNAL → 标记待验证
   ↓
4. Content Generation
   ↓
5. Output DAILY_CREATOR_RADAR_V2
```

## API Configuration

### Grok API
Key: xai-e9kLr132zjgG9b0nx1M497V0XnrKi1nIpr6mQG6QqqLOFak2wktLD3tNxNhXnszLt6HNXNZzDQqFEoJS
Endpoint: https://api.x.ai/v1

### X Search API
Use for trending topic detection and KOL post monitoring

## Quality Gates

- CONFIDENCE_SCORE >= 70: 直接输出
- CONFIDENCE_SCORE 40-69: 需要额外验证
- CONFIDENCE_SCORE < 40: 暂不输出
