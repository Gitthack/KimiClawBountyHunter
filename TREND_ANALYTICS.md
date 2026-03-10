# TREND_ANALYTICS

## Purpose
通过多数据源计算趋势速度（Trend Velocity），提高 Creator Radar 预测能力。

## Module Responsibility
从多个数据源收集趋势数据，计算 TREND_VELOCITY_SCORE，为 Creator Radar 提供趋势速度指标。

## Data Sources

### X / Grok API
获取指标：
- topic mentions (话题提及数)
- post engagement (帖子互动量)
- growth rate (增长率)
- sentiment score (情绪分数)

### GitHub API
获取指标：
- stars (总星标数)
- star velocity (星标增长速度)
- repo forks (分叉数)
- contributor growth (贡献者增长)
- issue/pr activity (活跃度)

### Developer Communities
监控来源：
- Hacker News (技术新闻热度)
- Reddit r/LocalLLaMA, r/MachineLearning (社区讨论)
- Discord servers (开发者社群)
- Telegram channels (技术频道)
- Stack Overflow (问题趋势)

## Trend Velocity Calculation

### TREND_VELOCITY_SCORE Formula

```
TREND_VELOCITY = 
  X_MENTION_GROWTH (30%) +
  GITHUB_STAR_VELOCITY (35%) +
  DEV_DISCUSSION_LEVEL (25%) +
  CROSS_PLATFORM_MOMENTUM (10%)
```

输出范围：0-100

### Component Breakdown

#### X_MENTION_GROWTH (0-100)
- 日提及数增长率 > 50%: 90-100
- 日提及数增长率 20-50%: 70-89
- 日提及数增长率 10-20%: 50-69
- 日提及数增长率 5-10%: 30-49
- 日提及数增长率 < 5%: 0-29

#### GITHUB_STAR_VELOCITY (0-100)
- 日增星标 > 1000: 90-100
- 日增星标 500-1000: 80-89
- 日增星标 200-500: 70-79
- 日增星标 100-200: 60-69
- 日增星标 50-100: 50-59
- 日增星标 < 50: 0-49

#### DEV_DISCUSSION_LEVEL (0-100)
- HN 首页 + Reddit 热榜 + Discord 高活跃: 90-100
- 两个平台高活跃: 70-89
- 一个平台高活跃: 50-69
- 多平台中等活跃: 30-49
- 低活跃: 0-29

#### CROSS_PLATFORM_MOMENTUM (0-100)
- 跨平台同步增长: 80-100
- 主要平台增长: 60-79
- 单一平台增长: 40-59
- 增长停滞: 0-39

## Trend Categories

### Hyper Growth (90-100)
- 特征：病毒式传播，跨平台爆发
- 行动：立即输出内容，抢占先机
- 示例：OpenClaw 初期增长

### Fast Growth (70-89)
- 特征：快速增长，开发者社区热议
- 行动：24小时内输出内容
- 示例：新框架发布

### Steady Growth (50-69)
- 特征：稳定增长，持续讨论
- 行动：纳入内容计划，择机发布
- 示例：工具更新

### Early Stage (30-49)
- 特征：早期信号，小众讨论
- 行动：监控观察，验证信号
- 示例：实验性项目

### Flat (0-29)
- 特征：增长停滞或下降
- 行动：过滤丢弃

## Integration with Creator Radar

### Updated Pipeline

```
Radar Scan
    ↓
Trend Analytics (NEW)
    ↓
Signal Verification
    ↓
Signal Scoring
    ↓
Content Generation
```

### Output Fields

新增字段：
- **TREND_VELOCITY_SCORE**: 趋势速度评分 (0-100)
- **TREND_CATEGORY**: 趋势分类 (Hyper/Fast/Steady/Early/Flat)
- **DATA_SOURCES**: 数据来源列表

### Example Output

```
HOT_SIGNAL: OpenClaw 本地 AI 助手爆发
TREND_VELOCITY_SCORE: 95/100
TREND_CATEGORY: Hyper Growth
DATA_SOURCES:
  - X: 日提及增长 340%
  - GitHub: 日增星标 15,000
  - HN: 首页 #1
  - Reddit: r/LocalLLaMA 热榜
```

## Quality Gates

- TREND_VELOCITY_SCORE >= 70: 高优先级处理
- TREND_VELOCITY_SCORE 50-69: 中优先级，持续监控
- TREND_VELOCITY_SCORE < 50: 低优先级，暂不处理

## Success Metrics

- 趋势预测准确率 (提前发现热点)
- 内容发布时机 (趋势爆发前)
- 内容传播效果 (与趋势速度相关性)
