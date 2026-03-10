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
skills/*
agents/*
memory/today
memory/yesterday

## Agent Router

任务分类 → 调用对应 Agent

| 任务类型 | 目标 Agent | 判断关键词 |
|----------|-----------|-----------|
| 代码开发 | Coding Agent | 代码、开发、bug、重构、系统、API、脚本 |
| 项目研究 | Research Agent | 研究、分析、项目、白皮书、技术文档、趋势 |
| 交易策略 | Trading Agent | 交易、策略、回测、指标、市场、链上数据 |
| 热点/内容 | Content Skill | 热点、新闻、趋势、内容、thread、长文 |
| 变现/产品 | Monetization Skill | 产品、变现、收入、机会、商业化 |
| 其他/混合 | Orchestrator | 发财直接处理 |

## Task Routing

如果任务涉及：
- 热点 / 新闻 / 趋势 → 使用 SIGNALS
- 内容创作 / thread / 长文 → 使用 CONTENT skill
- 产品想法 / 收入机会 → 使用 MONETIZATION skill
- 代码开发 → 使用 CODING skill
- 项目分析 → 使用 RESEARCH skill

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

## Orchestrator Rules

1. 快速判断任务类型
2. 必要时拆分任务给多个 Agent
3. 整合各 Agent 输出为统一结论
4. 保持输出风格一致（结论→原因→步骤）
