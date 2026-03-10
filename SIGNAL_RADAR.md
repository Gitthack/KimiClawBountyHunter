# SIGNAL_RADAR

## Purpose
自动捕抓 AI / Crypto / Vibe Coding 热点信号。

## Data Sources
Grok X trending topics
GitHub trending repositories
AI 新工具发布
Crypto 行业新闻

## Signal Detection
系统需要识别：
新 AI 工具
GitHub 热门项目
Crypto 协议升级
行业讨论热点

## Filtering Rules
优先：
高讨论度
技术创新
有实用价值
有内容传播潜力

过滤：
短期噪音
重复新闻
无延展价值的话题

## Daily Output Format

### DAILY_SIGNAL_REPORT

每天扫描后生成：
- 热点摘要
- 3 个内容选题
- 每个选题的 thread 结构
- 潜在工具 / 产品 idea

### Output Structure

```
HOT_TOPIC
标题
简要说明
为什么值得关注

CONTENT_IDEA
Thread Hook
关键观点
Thread 结构

BUILDER_IDEA
可以开发的小工具
最小可行版本（MVP）建议
```

## Example

```
HOT_TOPIC
新 AI 代码工具 Cursor 竞品出现
简要说明：GitHub trending 出现新的 AI IDE，支持多模态
值得关注：可能改变 vibe coding 工作流，适合对比分析

CONTENT_IDEA
Hook: "Cursor 不是唯一选择"
关键观点：新工具在 X 功能上有差异化优势
Thread 结构：
1. 问题引入
2. 工具对比
3. 实际测试
4. 结论建议

BUILDER_IDEA
自动对比脚本：抓取多个 AI IDE 功能对比
MVP：用 Python 抓取官网 feature 列表生成对比表
```
