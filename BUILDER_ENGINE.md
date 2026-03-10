# BUILDER_ENGINE

## Purpose
将 Creator Radar 发现的趋势自动转化为可构建的产品机会（micro-SaaS / 工具 / 数据产品）。

## Process

```
Signal Detection (from Radar)
    ↓
Opportunity Analysis (市场/技术/竞争分析)
    ↓
Product Idea (定义产品核心价值)
    ↓
MVP Plan (最小可行产品规划)
    ↓
Monetization (变现模式设计)
    ↓
BUILDER_PRODUCT (输出产品方案)
```

## Input
来自 Creator Radar 的 VERIFIED_OPPORTUNITY：
- HOT_SIGNAL (趋势摘要)
- SIGNAL_SCORE (三维评分)
- CONTENT_FORMAT (内容类型)
- SIGNAL_SOURCE (信号来源)

## Output
BUILDER_PRODUCT 包含：
- PRODUCT_NAME (产品名称)
- PROBLEM (解决什么问题)
- SOLUTION (解决方案)
- MVP (最小可行产品)
- TECH_STACK (技术栈)
- TIME_TO_BUILD (开发时间)
- TARGET_USERS (目标用户)
- MONETIZATION (变现方式)

## Opportunity Analysis Criteria

### 市场维度
- 趋势热度 (SIGNAL_SCORE CONTENT > 70)
- 目标用户规模
- 竞争程度
- 进入壁垒

### 技术维度
- 技术可行性 (SIGNAL_SCORE TECH > 70)
- 开发复杂度
- 依赖风险
- 维护成本

### 变现维度
- 付费意愿 (SIGNAL_SCORE BUILDER > 60)
- 变现路径清晰度
- 定价空间
- 生命周期价值

## Selection Rules

仅当以下全部满足时生成 BUILDER_PRODUCT：
1. SIGNAL_STATUS = VERIFIED_OPPORTUNITY
2. SIGNAL_SCORE >= 200
3. BUILDER_OPPORTUNITY >= 70
4. MVP 可在 4 周内完成

## Product Types

### Micro-SaaS
- 月订阅模式
- 自助服务
- 低客单价 ($10-100/月)
- 高毛利

### Tool / Utility
- 一次性付费或 Freemium
- 解决特定痛点
- 快速启动

### Data Product
- 基于 Radar 数据
- API 或报告形式
- 订阅或按量付费

## Success Metrics

- 产品完成率 (MVP 发布)
- 用户获取成本 (CAC)
- 月收入 (MRR)
- 产品-市场契合度 (PMF)
