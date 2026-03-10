# CREATOR_RADAR

## Purpose
每天扫描 AI / Crypto / GitHub 热点，为两个 X 账号生成内容候选。

## Account Roles

### ACCOUNT_A
**定位**: 个人 IP - AI + Crypto builder
**内容方向**: 研究 / 投研 thread
**风格**: 深度分析、观点鲜明、数据驱动

### ACCOUNT_B
**定位**: AI & GitHub Radar
**内容方向**: 分享 GitHub repo、AI 工具、每日趋势
**风格**: 快速发现、实用导向、清单式

## Data Sources
Grok X trending
GitHub trending repositories
AI 新工具发布
Crypto 行业新闻

## Filtering Rules
优先：
技术创新
开发者关注
传播潜力

过滤：
重复新闻
短期噪音

## Output Structure

### DAILY_CREATOR_RADAR

#### ACCOUNT_A_CONTENT
生成 1–2 个 thread idea
- Thread Hook
- 关键观点
- Thread 结构

#### ACCOUNT_B_CONTENT
生成 3–5 个 repo / 工具
- Repo name
- GitHub link
- 一句话介绍
- 核心功能
- 使用场景

## Daily Workflow

```
Signal Scan → Topic Filtering → Content Generation → Creator Radar Report
```

1. 扫描信号（AI / Crypto / GitHub）
2. 过滤筛选（按账号定位）
3. 生成内容（Thread + Repo 清单）
4. 输出报告（可直接发布或修改）
