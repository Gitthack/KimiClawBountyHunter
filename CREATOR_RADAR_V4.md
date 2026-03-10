# CREATOR_RADAR_V4

## Output Structure

### DAILY_CREATOR_RADAR_V4

#### TOP_SIGNALS (10 个候选信号)
按 SIGNAL_SCORE 排序

#### ACCOUNT_A_CONTENT (2 个 Thread 机会)
选择 SIGNAL_SCORE 最高的 2 个信号
生成完整 thread 内容

#### ACCOUNT_B_CONTENT (5 个 Repo / Tool)
GitHub trending 和工具发现
包含详细信息和评分

#### BUILDER_IDEA (3 个产品想法)
基于信号提取的可实现产品
包含 MVP 建议

---

## Thread 输出结构

### CONTENT_THREAD
THREAD_HOOK: 吸引人的开头句
THREAD_STRUCTURE:
  1. Context - 为什么这个趋势出现
  2. Insight - 核心技术变化
  3. Impact - 对 builder / AI / crypto 的影响
  4. Takeaway - 为什么值得关注

---

## Repo Radar 输出结构

### REPO_RADAR
REPO_NAME: 项目名称
GITHUB_LINK: https://github.com/...
SUMMARY: 一句话介绍
CORE_FEATURES:
  - 核心功能 1
  - 核心功能 2
  - 核心功能 3
USE_CASES: 适合什么场景使用
SIGNAL_SCORE: 项目质量评分

---

## Builder Idea 输出结构

### PRODUCT_IDEA
**Problem**: 解决什么问题
**Solution**: 解决方案是什么
**MVP**: 最小可行产品描述
**Potential users**: 目标用户是谁
**Tech stack**: 建议技术栈
**Time to MVP**: 预计开发时间
**Monetization**: 潜在变现方式

---

## Daily Workflow v4

```
1. Scan RADAR_WATCHLIST 所有来源
   ↓
2. Collect 10-15 个候选信号
   ↓
3. Score each signal (TECH/CONTENT/BUILDER)
   ↓
4. Filter top 10 signals
   ↓
5. Generate content:
   ├── ACCOUNT_A: 2 个 Thread (SIGNAL_SCORE > 200)
   ├── ACCOUNT_B: 5 个 Repo/Tool
   └── BUILDER_IDEA: 3 个产品想法
   ↓
6. Output DAILY_CREATOR_RADAR_V4
```

## Quality Standards

### ACCOUNT_A Thread
- SIGNAL_SCORE >= 200
- THREAD_HOOK 吸引力测试
- 结构完整 (Context→Insight→Impact→Takeaway)
- 可直接发布

### ACCOUNT_B Repo
- GitHub Stars > 1000 或 快速增长
- 核心功能明确
- 使用场景清晰
- SIGNAL_SCORE >= 70

### BUILDER_IDEA
- 与信号直接相关
- MVP 2-4 周可实现
- 目标用户明确
- 有变现潜力
