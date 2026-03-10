# CREATOR_DASHBOARD

## Purpose
将 Creator Radar、Trend Analytics、Builder Engine 的结果汇总为每日看板并发送到 Telegram。

## Dashboard Components

### 1. TOP_TREND
每日最热趋势（TREND_VELOCITY_SCORE 最高）
- 趋势名称
- TREND_VELOCITY_SCORE
- TREND_CATEGORY
- 简要说明

### 2. THREAD_IDEAS
ACCOUNT_A 内容选题（2个 Thread）
- Thread Hook
- SIGNAL_SCORE
- 发布建议

### 3. REPO_RADAR
ACCOUNT_B GitHub/工具发现（5个 Repo）
- Repo 名称
- 一句话介绍
- GitHub 链接
- SIGNAL_SCORE

### 4. BUILDER_IDEAS
产品构建机会（3个 Idea）
- PRODUCT_NAME
- PROBLEM
- MVP 概述
- TIME_TO_BUILD

## Telegram Output Format

```
🚀 CREATOR RADAR DASHBOARD
📅 2026-03-10

🔥 Top Trend
{TREND_NAME}
Velocity: {TREND_VELOCITY_SCORE}/100 | {TREND_CATEGORY}
{ONE_LINE_SUMMARY}

🧵 Thread Ideas

1️⃣ {THREAD_HOOK_1}
   Score: {SIGNAL_SCORE}/300
   Status: {PUBLISH_RECOMMENDATION}

2️⃣ {THREAD_HOOK_2}
   Score: {SIGNAL_SCORE}/300
   Status: {PUBLISH_RECOMMENDATION}

📦 Repo Radar

1. {REPO_NAME_1}
   {ONE_LINE_SUMMARY}
   ⭐ {STARS} | Score: {SIGNAL_SCORE}
   🔗 {GITHUB_LINK}

2. {REPO_NAME_2}
   ...

3. {REPO_NAME_3}
   ...

4. {REPO_NAME_4}
   ...

5. {REPO_NAME_5}
   ...

🛠 Builder Ideas

💡 {PRODUCT_NAME_1}
   Problem: {PROBLEM}
   MVP: {MVP_SUMMARY}
   Time: {TIME_TO_BUILD}

💡 {PRODUCT_NAME_2}
   ...

💡 {PRODUCT_NAME_3}
   ...

---
🤖 Powered by Kings Creator OS
📊 Next Update: Tomorrow 9:00 AM
```

## Trigger
Creator Radar Pipeline v5 完成后自动生成并发送。

## Flow

```
Creator Radar Pipeline v5 Complete
    ↓
Aggregate Dashboard Data
    ↓
Format for Telegram
    ↓
Send to Telegram Channel
```

## Configuration

### Telegram Settings
- Target: Telegram Channel/Group
- Format: Markdown
- Include: Links, scores, recommendations
- Frequency: Daily (after Radar scan)

### Content Selection
- TOP_TREND: TREND_VELOCITY_SCORE 最高
- THREAD_IDEAS: SIGNAL_SCORE > 200 的前 2 个
- REPO_RADAR: SIGNAL_SCORE > 70 的前 5 个
- BUILDER_IDEAS: 全部 3 个（已筛选过）

## Example Output

```
🚀 CREATOR RADAR DASHBOARD
📅 2026-03-10

🔥 Top Trend
OpenClaw - 本地 AI 助手爆发
Velocity: 95/100 | 🔥 Hyper Growth
GitHub 史上增长最快，210K+ stars，创始人加入 OpenAI

🧵 Thread Ideas

1️⃣ "GitHub 史上增长最快的开源项目，9天从 9k 到 210k stars..."
   Score: 285/300
   Status: 🟢 立即发布

2️⃣ "EigenLayer 不只想做 Restaking，它想成为'区块链界的 AWS'..."
   Score: 265/300
   Status: 🟢 今日发布

📦 Repo Radar

1. OpenClaw
   完全本地运行的个人 AI 助手
   ⭐ 210K+ | Score: 95
   🔗 github.com/openclaw/openclaw

2. LangGraph
   企业级 Agent 工作流编排
   ⭐ 140K+ | Score: 88
   🔗 github.com/langchain-ai/langgraph

...

🛠 Builder Ideas

💡 OpenClaw Skills Directory
   Problem: Skills 分散，开发者难以发现
   MVP: 网站展示热门 Skills + 搜索
   Time: 1-2 天

...

---
🤖 Powered by Kings Creator OS
📊 Next Update: Tomorrow 9:00 AM
```
