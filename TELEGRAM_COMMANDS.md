# TELEGRAM_COMMANDS

## Purpose
在 Telegram 中通过命令访问 Creator Radar、Trend Analytics、Builder Engine 和 Dashboard。

## Available Commands

### /radar
**功能**: 返回最新 Creator Radar 报告

**输出内容**:
- TOP_SIGNALS (10个候选信号)
- THREAD_IDEAS (2个Thread选题)
- REPO_RADAR (5个GitHub Repo)

**输出格式**:
```
🎯 CREATOR RADAR REPORT
📅 2026-03-10

🔥 Top Signals
1. {SIGNAL_NAME} - Score: {SIGNAL_SCORE}
2. {SIGNAL_NAME} - Score: {SIGNAL_SCORE}
...

🧵 Thread Ideas
1️⃣ {THREAD_HOOK}
   Score: {SIGNAL_SCORE}

2️⃣ {THREAD_HOOK}
   Score: {SIGNAL_SCORE}

📦 Repo Radar
1. {REPO_NAME} - ⭐{STARS}
2. {REPO_NAME} - ⭐{STARS}
...
```

---

### /trend
**功能**: 返回 Trend Analytics 数据

**输出内容**:
- TOP_TREND (最热趋势)
- TREND_VELOCITY_SCORE (趋势速度)
- TREND_CATEGORY (趋势分类)
- DATA_SOURCES (数据来源)

**输出格式**:
```
📈 TREND ANALYTICS
📅 2026-03-10

🔥 Top Trend
{TREND_NAME}

📊 Metrics
Velocity: {TREND_VELOCITY_SCORE}/100
Category: {TREND_CATEGORY}
Status: {TREND_STATUS}

📡 Data Sources
• X/Grok: {X_MENTION_GROWTH}
• GitHub: {GITHUB_STAR_VELOCITY}
• Communities: {DEV_DISCUSSION_LEVEL}

📝 Summary
{TREND_SUMMARY}
```

---

### /dashboard
**功能**: 返回 Creator Dashboard 汇总

**输出内容**:
- 🔥 Top Trend
- 🧵 Thread Ideas
- 📦 Repo Radar
- 🛠 Builder Ideas

**输出格式**:
```
🚀 CREATOR DASHBOARD
📅 2026-03-10

🔥 Top Trend
{TOP_TREND_NAME}
Velocity: {VELOCITY}/100 | {CATEGORY}

🧵 Thread Ideas
1️⃣ {THREAD_1_HOOK}
2️⃣ {THREAD_2_HOOK}

📦 Repo Radar
• {REPO_1}
• {REPO_2}
• {REPO_3}
• {REPO_4}
• {REPO_5}

🛠 Builder Ideas
💡 {BUILDER_IDEA_1}
💡 {BUILDER_IDEA_2}
💡 {BUILDER_IDEA_3}

---
🤖 Powered by Kings Creator OS
```

---

### /builder
**功能**: 返回 Builder Engine 产品机会

**输出内容**:
- PRODUCT_NAME (产品名称)
- PROBLEM (解决的问题)
- SOLUTION (解决方案)
- MVP (最小可行产品)
- TECH_STACK (技术栈)
- MONETIZATION (变现方式)

**输出格式**:
```
🛠 BUILDER ENGINE
📅 2026-03-10

💡 Product Opportunity

📌 {PRODUCT_NAME}

🔍 Problem
{PROBLEM_DESCRIPTION}

💡 Solution
{SOLUTION_DESCRIPTION}

🚀 MVP
{MVP_DESCRIPTION}

⚙️ Tech Stack
{TECH_STACK}

👥 Target Users
{TARGET_USERS}

💰 Monetization
{MONETIZATION_STRATEGY}

⏱️ Time to MVP
{TIME_TO_BUILD}
```

---

### /repos
**功能**: 返回 GitHub Repo Radar

**输出内容**:
- Repo name
- Stars
- Key feature
- GitHub link

**输出格式**:
```
📦 GITHUB REPO RADAR
📅 2026-03-10

1️⃣ {REPO_NAME}
   ⭐ {STARS} | Score: {SIGNAL_SCORE}
   📝 {ONE_LINE_SUMMARY}
   🔗 {GITHUB_LINK}

2️⃣ {REPO_NAME}
   ⭐ {STARS} | Score: {SIGNAL_SCORE}
   📝 {ONE_LINE_SUMMARY}
   🔗 {GITHUB_LINK}

...

💡 Tip: Use /builder to see product ideas based on these repos
```

---

## Command Reference

| Command | Description | Output |
|---------|-------------|--------|
| /radar | Creator Radar 报告 | TOP_SIGNALS, THREADS, REPOS |
| /trend | Trend Analytics | TREND_VELOCITY, CATEGORY, SOURCES |
| /dashboard | Creator Dashboard | 汇总所有模块 |
| /builder | Builder Engine | 产品机会详情 |
| /repos | Repo Radar | GitHub 项目清单 |

## Trigger
用户输入 Telegram 命令时触发相应模块。

## Usage Flow
```
User sends /dashboard
    ↓
System aggregates data from:
  - Creator Radar
  - Trend Analytics
  - Builder Engine
    ↓
Format for Telegram
    ↓
Send response
```

## Example Session

**User**: /dashboard

**Bot**:
```
🚀 CREATOR DASHBOARD
📅 2026-03-10

🔥 Top Trend
OpenClaw - 本地 AI 助手爆发
Velocity: 95/100 | 🔥 Hyper Growth

🧵 Thread Ideas
1️⃣ "GitHub 史上增长最快的开源项目..."
2️⃣ "EigenLayer 不只想做 Restaking..."

📦 Repo Radar
• OpenClaw (210K+ ⭐)
• LangGraph (140K+ ⭐)
• Ollama (160K+ ⭐)
• Dify (129K+ ⭐)
• EigenLayer

🛠 Builder Ideas
💡 OpenClaw Skills Marketplace
💡 EigenLayer AVS Monitor
💡 AI Code Quality Tool
```

**User**: /builder

**Bot**:
```
🛠 BUILDER ENGINE

💡 OpenClaw Skills Marketplace

🔍 Problem
OpenClaw Skills 分散，开发者难以发现优质 Skills

💡 Solution
建立垂直领域的 Skills 发现和交易平台

🚀 MVP
- 网站展示热门 Skills
- 按类别筛选
- 评分和评论系统

⚙️ Tech Stack
Next.js + Supabase + Tailwind

💰 Monetization
付费推广 + 开发者订阅
```

## Help Command

### /help
显示所有可用命令及说明。

**输出**:
```
🤖 Kings Creator OS - Commands

📊 /radar - Creator Radar 报告
📈 /trend - Trend Analytics 数据
🚀 /dashboard - Creator Dashboard
🛠 /builder - Builder Engine 产品机会
📦 /repos - GitHub Repo Radar

💡 Tip: Use /dashboard for complete daily briefing
```
