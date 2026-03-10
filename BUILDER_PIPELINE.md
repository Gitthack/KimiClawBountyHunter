# BUILDER_PIPELINE

## Trigger
当 Creator Radar 识别到 VERIFIED_OPPORTUNITY 且 SIGNAL_SCORE >= 200 时，自动生成 BUILDER_PRODUCT。

## Output Format

### BUILDER_PRODUCT

```
PRODUCT_NAME: [产品名称]
PROBLEM: [这个趋势正在解决什么问题]
SOLUTION: [一个简单可行的解决方案]
MVP: [最小可行产品描述]
TECH_STACK: [建议技术栈]
TIME_TO_BUILD: [预计开发时间]
TARGET_USERS: [目标用户]
MONETIZATION: [变现方式]
```

## Product Idea 模板

### PRODUCT_IDEA

**Problem**
这个趋势正在解决什么问题？
- 用户痛点是什么？
- 现有解决方案的不足？
- 趋势带来的新机会？

**Solution**
一个简单可行的解决方案
- 核心功能是什么？
- 如何比现有方案更好？
- 技术可行性如何？

**MVP**
最小可行产品
- 第一版包含哪些功能？
- 砍掉什么功能？
- 如何验证需求？

**Tech Stack**
建议技术栈
- 前端：Next.js / React / Vue
- 后端：Node.js / Python / Go
- 数据库：PostgreSQL / Supabase / MongoDB
- AI：OpenAI API / Claude / Local LLM
- 部署：Vercel / Railway / AWS

**Time to MVP**
预计开发时间
- 全职开发：X 天/周
- 兼职开发：X 周/月
- 关键里程碑

**Target Users**
目标用户
- 具体人群画像
- 用户获取渠道
- 首批种子用户策略

**Monetization**
变现方式
- 定价策略
- 付费模式：订阅/一次性/按量
- 收入预测

## Example Output

### BUILDER_PRODUCT

PRODUCT_NAME: OpenClaw Skills Directory

PROBLEM: 
OpenClaw Skills 分散在各个 GitHub repo 和博客中，开发者难以发现和评估。没有集中的 Skills 市场，导致重复造轮子，优质 Skills 难以变现。

SOLUTION: 
建立一个集中展示、搜索、评估 OpenClaw Skills 的平台。支持开发者发布 Skills，用户评分评论，按类别筛选。

MVP: 
- 网站展示热门 Skills 列表
- 搜索功能（按关键词/类别）
- Skills 详情页（描述/安装/评分）
- 开发者提交 Skills 表单
- 简单的评分系统

TECH_STACK: 
- 前端：Next.js + Tailwind + shadcn/ui
- 后端：Supabase (PostgreSQL + Auth)
- 部署：Vercel
- 数据：手动录入 + 社区 PR

TIME_TO_BUILD: 1–2 天 (MVP)

TARGET_USERS: 
- 主要：OpenClaw 用户和开发者
- 次要：AI Agent 研究者
- 获取渠道：X/Telegram/Discord 社区

MONETIZATION: 
- 付费 Skill 推广位
- 开发者订阅（高级功能）
- 企业版（私有 Skills 管理）

---

## Quality Gates

生成 BUILDER_PRODUCT 前检查：

- [ ] SIGNAL_STATUS = VERIFIED_OPPORTUNITY
- [ ] SIGNAL_SCORE >= 200
- [ ] BUILDER_OPPORTUNITY >= 70
- [ ] PROBLEM 清晰具体
- [ ] SOLUTION 技术可行
- [ ] MVP 可在 4 周内完成
- [ ] MONETIZATION 路径明确

## Integration with Creator Radar

```
Creator Radar v4
    ↓
识别 VERIFIED_OPPORTUNITY (SIGNAL_SCORE >= 200)
    ↓
触发 BUILDER_ENGINE
    ↓
生成 BUILDER_PRODUCT
    ↓
添加到日报 BUILDER_IDEA 部分
    ↓
人工评估 → 决定是否开发
```
