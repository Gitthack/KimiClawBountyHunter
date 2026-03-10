# RADAR_SIGNAL_SCORING

## 评分维度

每个信号按三个维度评分：

### TECH_IMPACT (技术影响力)
权重: 40%
范围: 0-100
评估标准:
- 技术创新程度 (30%)
- 解决实际痛点 (30%)
- 架构设计质量 (20%)
- 可扩展性 (20%)

### CONTENT_POTENTIAL (内容传播潜力)
权重: 35%
范围: 0-100
评估标准:
- 话题讨论热度 (35%)
- 社交媒体传播度 (30%)
- 争议性/新颖性 (20%)
- 目标受众匹配度 (15%)

### BUILDER_OPPORTUNITY (可构建产品机会)
权重: 25%
范围: 0-100
评估标准:
- MVP 可行性 (30%)
- 市场需求明确度 (30%)
- 变现路径清晰度 (25%)
- 竞争壁垒 (15%)

## 总分计算

SIGNAL_SCORE = TECH_IMPACT + CONTENT_POTENTIAL + BUILDER_OPPORTUNITY

范围: 0-300

## 评分等级

| 总分 | 等级 | 处理建议 |
|------|------|----------|
| 250-300 | 极高 | 立即输出，优先发布 |
| 200-249 | 高 | 今日输出，重点推荐 |
| 150-199 | 中 | 备选内容，条件发布 |
| 100-149 | 低 | 暂不输出，持续观察 |
| <100 | 极低 | 过滤丢弃 |

## 评分示例

### OpenClaw 案例
TECH_IMPACT: 95 (本地 AI 架构革新)
CONTENT_POTENTIAL: 90 (GitHub 历史记录)
BUILDER_OPPORTUNITY: 85 (插件生态)
TOTAL: 270/300 → 极高优先级

### 新 AI 工具案例
TECH_IMPACT: 70 (功能改进)
CONTENT_POTENTIAL: 75 (有一定讨论)
BUILDER_OPPORTUNITY: 60 (竞争激烈)
TOTAL: 205/300 → 高优先级
