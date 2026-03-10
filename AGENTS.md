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
| 项目研究 | RESEARCH | 研究、分析、项目、白皮书、技术文档 |
| 内容创作 | CONTENT_ENGINE | thread、长文、解读、内容生成 |
| 工具/产品 | BUILDER_ENGINE | 工具、产品、MVP、自动化脚本 |
| 变现分析 | MONETIZATION_ENGINE | 变现、收入、机会、商业化、付费 |
| 代码开发 | Coding Agent | 代码、开发、bug、重构、API、脚本 |
| 交易策略 | Trading Agent | 交易、策略、回测、指标、市场、链上 |
| 其他/混合 | Orchestrator | 发财直接处理 |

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
1. 扫描热点 (Signal Radar)
   ↓
2. 生成内容选题 (Creator Radar)
   ↓
   ├── ACCOUNT_A: 深度 Thread
   └── ACCOUNT_B: Repo 清单
   ↓
3. 识别工具或产品机会
   ↓
4. 更新 memory
```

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
