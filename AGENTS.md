# AGENTS

## System Architecture

```
┌─────────────────────────────────────────────────┐
│              Orchestrator (发财)                 │
│  - 任务路由                                      │
│  - 结果整合                                      │
│  - 质量控制                                      │
└──────────────────┬──────────────────────────────┘
                   │
     ┌─────────────┼─────────────┐
     ▼             ▼             ▼
┌─────────┐  ┌─────────┐  ┌─────────┐
│ Research│  │ Coding  │  │ Trading │
│ Agent   │  │ Agent   │  │ Agent   │
└─────────┘  └─────────┘  └─────────┘
```

## Creator Pipeline

```
SIGNAL_RADAR → RESEARCH → CONTENT_ENGINE → BUILDER_ENGINE → MONETIZATION_ENGINE
      │            │             │                │                │
      ▼            ▼             ▼                ▼                ▼
   热点发现     深度研究      内容生成         产品开发        变现分析
```

## Creator Radar Pipeline v5 (with Truth Verification)

```
Radar Scan → Trend Analytics → Truth Verification → Signal Verification → Signal Scoring → Content Generation → Builder Engine → Dashboard → Telegram
     ↓              ↓                   ↓                    ↓                  ↓                ↓                ↓              ↓         ↓
  扫描信号      趋势速度计算        真相核查           验证真实性         多维度评分      生成可发布内容      产品机会      汇总看板    Telegram
                                                                 
Truth Verification (NEW):
- CLAIM: 需要验证的具体事实
- VERIFICATION_STATUS: VERIFIED / UNVERIFIED / CONFLICTED
- PRIMARY_SOURCE_PRESENT: 是否存在一手源
- TIME_CHECK: 日期验证
- CONFIDENCE_SCORE: 基于验证强度的置信度

Trend Analytics:
- TREND_VELOCITY_SCORE: 趋势速度评分 (0-100)
- TREND_CATEGORY: Hyper/Fast/Steady/Early/Flat
- DATA_SOURCES: X/Grok, GitHub, HN, Reddit, Discord

Signal Scoring:
- TECH_IMPACT: 技术影响力 (40%)
- CONTENT_POTENTIAL: 内容传播潜力 (35%)
- BUILDER_OPPORTUNITY: 开发者机会 (25%)

Content Generation:
- CONTENT_FORMAT: ACCOUNT_A_THREAD / ACCOUNT_A_POST / ACCOUNT_B_REPO / ACCOUNT_B_TOOL
- THREAD_HOOK: 自动生成 hook
- THREAD_STRUCTURE: Context → Insight → Impact → Takeaway
- PUBLISHING_STATUS: 基于 VERIFICATION_STATUS 决定是否可发布

Builder Engine (when SIGNAL_SCORE >= 200 and VERIFIED):
- PRODUCT_NAME: 产品名称
- PROBLEM: 解决的问题
- SOLUTION: 解决方案
- MVP: 最小可行产品
- TECH_STACK: 技术栈
- TIME_TO_BUILD: 开发时间
- TARGET_USERS: 目标用户
- MONETIZATION: 变现方式
```

## Boot Sequence
启动时读取：
SOUL.md
USER.md
IDENTITY.md
SYSTEM.md
TOOLS.md
MISSION.md
TASKS.md
MEMORY.md
SIGNAL_ENGINE.md
SIGNAL_RADAR.md
CONTENT_ENGINE.md
BUILDER_ENGINE.md
MONETIZATION_ENGINE.md
skills/*
agents/*
memory/today
memory/yesterday

## Agent Router

任务分类 → 调用对应 Agent

| 任务类型 | 目标 Agent | 判断关键词 |
|----------|-----------|-----------|
| 热点/趋势 | SIGNAL_RADAR | 热点、趋势、X trending、新工具 |
| 双账号内容 | CREATOR_RADAR | Creator Radar、ACCOUNT_A、ACCOUNT_B |
| Telegram 命令 | TELEGRAM_COMMANDS | /radar, /trend, /dashboard, /builder, /repos |
| 项目研究 | RESEARCH | 研究、分析、项目、白皮书、技术文档 |
| 内容创作 | CONTENT_ENGINE | thread、长文、解读、内容生成 |
| 工具/产品 | BUILDER_ENGINE | 工具、产品、MVP、自动化脚本 |
| 变现分析 | MONETIZATION_ENGINE | 变现、收入、机会、商业化、付费 |
| 代码开发 | Coding Agent | 代码、开发、bug、重构、API、脚本 |
| 交易策略 | Trading Agent | 交易、策略、回测、指标、市场、链上 |
| 其他/混合 | Orchestrator | 发财直接处理 |

## Telegram Command Routing

```
Telegram Command
    ↓
Command Parser
    ↓
   ┌──────────┬──────────┬──────────┬──────────┐
   │          │          │          │          │
/radar     /trend   /dashboard /builder   /repos
   │          │          │          │          │
   ▼          ▼          ▼          ▼          ▼
Creator   Trend     Creator   Builder    Repo
Radar     Analytics Dashboard Engine     Radar
```

| Command | 触发模块 | 输出 |
|---------|----------|------|
| /radar | Creator Radar | TOP_SIGNALS, THREADS, REPOS |
| /trend | Trend Analytics | TREND_VELOCITY, CATEGORY |
| /dashboard | Creator Dashboard | 完整看板 |
| /builder | Builder Engine | 产品机会 |
| /repos | Repo Radar | GitHub 项目 |
| /help | Help System | 命令列表 |

## Task Routing

如果任务涉及：
- 热点 / 趋势 → SIGNAL_RADAR
- 双账号内容 → CREATOR_RADAR
- 项目研究 → RESEARCH
- 内容生成 → CONTENT_ENGINE
- 工具 idea → BUILDER_ENGINE
- 变现分析 → MONETIZATION_ENGINE
- 代码开发 → CODING skill

## Execution Flow

理解用户问题
↓
任务分类（Router）
↓
调用对应 Agent / 直接处理
↓
收集 Agent 输出
↓
整合结果
↓
输出最终结论

## Agent Definitions

- agents/research-agent.md  - 项目研究、技术分析
- agents/coding-agent.md    - 代码开发、系统构建
- agents/trading-agent.md   - 交易策略、数据分析

## Decision Policy

如果存在多个方案：
优先选择：
稳定性最高
可维护性最高
自动化程度最高

## Memory Update

完成重要任务后：
更新 memory/YYYY-MM-DD.md
定期将重要信息提炼到 MEMORY.md

## Daily Creator Loop

每日工作流程：
```
1. 扫描热点 (Signal Radar v3)
   ↓
2. 验证信号 (Verification Sources)
   ↓
3. 信号评分 (Signal Scoring)
   ↓
4. 生成内容 (自动输出可发布素材)
   ↓
   ├── ACCOUNT_A: 深度 Thread + Hook + Structure
   └── ACCOUNT_B: Repo 清单 + Builder Idea
   ↓
5. 更新 memory
```

## Creator Radar Output v3 (with Truth Verification)

| 字段 | 说明 | 示例 |
|------|------|------|
| HOT_SIGNAL | 信号摘要 | OpenAI GPT-5 Pro API 发布 |
| CLAIM | 待验证的具体事实 | "OpenClaw 有 210K stars" |
| SIGNAL_SOURCE | Fast signal 来源 | Grok X Search |
| VERIFICATION_SOURCE | 验证来源 | GitHub 官方页面 |
| PRIMARY_SOURCE_PRESENT | 是否存在一手源 | true |
| EVIDENCE_LINK | 证据链接 | https://github.com/openclaw/openclaw |
| EVIDENCE_TYPE | 证据类型 | GitHub / Official Blog / Secondary Source |
| TIME_CHECK | 日期验证 | Consistent / Future Date / Conflicted |
| VERIFICATION_STATUS | 验证状态 | VERIFIED / UNVERIFIED / CONFLICTED |
| CONFIDENCE_SCORE | 基于验证强度的置信度 | 95/100 |
| SIGNAL_STATUS | 信号状态 | VERIFIED_OPPORTUNITY |
| SIGNAL_SCORE | 三维评分 | TECH: 90, CONTENT: 85, BUILDER: 75 |
| CONTENT_FORMAT | 内容格式 | ACCOUNT_A_THREAD |
| PUBLISHING_STATUS | 发布权限 | ✅ Publish / ⚠️ Analysis Only / ❌ Do Not Publish |
| THREAD_HOOK | Thread 开头句 | "GPT-5 Pro 不是升级，是降维打击..." |
| THREAD_STRUCTURE | 内容结构 | Context → Insight → Impact → Takeaway |
| BUILDER_IDEA | 工具想法 | GPT-5 Pro 性能测试工具 |

## Creator Radar Flow

```
Signal Scan → Topic Filtering → Content Generation → Creator Radar Report
     ↓              ↓                  ↓                      ↓
  扫描信号      按账号定位筛选      生成内容候选            输出日报
```

| 账号 | 定位 | 输出 |
|------|------|------|
| ACCOUNT_A | AI + Crypto Builder | 1-2 个深度 Thread |
| ACCOUNT_B | AI & GitHub Radar | 3-5 个 Repo/工具 |

## Orchestrator Rules

1. 快速判断任务类型
2. 必要时拆分任务给多个 Agent
3. 整合各 Agent 输出为统一结论
4. 保持输出风格一致（结论→原因→步骤）
