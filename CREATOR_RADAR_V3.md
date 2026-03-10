# CREATOR_RADAR_V3

## Output Structure

### DAILY_CREATOR_RADAR_V3

#### HOT_SIGNAL
信号摘要

#### SIGNAL_METADATA
SIGNAL_SOURCE: Fast signal 来源
VERIFICATION_SOURCE: 验证来源
CONFIDENCE_SCORE: 信号置信度 (0-100)
SIGNAL_STATUS: VERIFIED_OPPORTUNITY / UNVERIFIED_SIGNAL

#### SIGNAL_SCORE
TECH_IMPACT: 技术影响力评分 (0-100)
CONTENT_POTENTIAL: 内容传播潜力评分 (0-100)
BUILDER_OPPORTUNITY: 开发者机会评分 (0-100)

#### CONTENT_GENERATION
CONTENT_FORMAT: ACCOUNT_A_THREAD / ACCOUNT_A_POST / ACCOUNT_B_REPO / ACCOUNT_B_TOOL
THREAD_HOOK: 生成 thread 开头句
THREAD_STRUCTURE: 
  1. Context - 为什么这个趋势出现
  2. Insight - 核心技术变化
  3. Impact - 对 builder / AI / crypto 的影响
  4. Takeaway - 为什么值得关注
BUILDER_IDEA: 可实现的小工具或自动化 idea

## Thread Structure Template

### Standard Thread Structure

```
1. Context
   - 为什么这个趋势现在出现
   - 背景信息和历史脉络
   - 触发因素

2. Insight
   - 核心技术变化是什么
   - 与之前的区别
   - 技术突破点

3. Impact
   - 对 builder 的影响
   - 对 AI 行业的影响
   - 对 crypto 的影响（如相关）

4. Takeaway
   - 为什么值得关注
   - 行动建议
   - 未来展望
```

## Content Format Types

### ACCOUNT_A_THREAD
- 深度分析型 thread
- 1500-3000 字符
- 4-8 条推文
- 适合复杂技术话题

### ACCOUNT_A_POST
- 短观点型帖子
- 300-800 字符
- 1-2 条推文
- 适合快速评论

### ACCOUNT_B_REPO
- GitHub repo 介绍
- 包含：repo link, 一句话介绍, 核心功能, 使用场景
- 适合工具发现

### ACCOUNT_B_TOOL
- AI 工具介绍
- 包含：工具链接, 功能亮点, 使用场景, 定价信息
- 适合产品推荐

## Signal Score Calculation

| 维度 | 权重 | 评估标准 |
|------|------|----------|
| TECH_IMPACT | 40% | 技术创新度、解决痛点程度 |
| CONTENT_POTENTIAL | 35% | 话题性、传播度、讨论热度 |
| BUILDER_OPPORTUNITY | 25% | 可构建产品、变现机会 |

### Score Interpretation
- 80-100: 高优先级，立即处理
- 60-79: 中优先级，今日输出
- 40-59: 低优先级，观察跟踪
- <40: 暂不处理

## Creator Pipeline

```
Radar Scan
    ↓
Signal Verification
    ↓
Signal Scoring (TECH_IMPACT × CONTENT_POTENTIAL × BUILDER_OPPORTUNITY)
    ↓
Content Generation (自动匹配 CONTENT_FORMAT)
    ↓
Creator Radar Report (DAILY_CREATOR_RADAR_V3)
```

## Repo Radar Output Structure

### ACCOUNT_B_REPO
- **Repo name**: 项目名称
- **GitHub link**: https://github.com/...
- **一句话介绍**: 核心功能一句话概括
- **核心功能**: 3-5 个关键特性
- **使用场景**: 适合什么场景使用
- **SIGNAL_SCORE**: 项目质量评分

## Quality Gates

### 输出前检查
- CONFIDENCE_SCORE >= 60
- SIGNAL_SCORE 总分 >= 150
- THREAD_HOOK 吸引力测试
- CONTENT_FORMAT 正确匹配

### 发布建议
- SIGNAL_SCORE >= 200: 立即发布
- SIGNAL_SCORE 150-199: 今日发布
- SIGNAL_SCORE 100-149: 明日发布
- SIGNAL_SCORE < 100: 暂不发布
