# Crystal Research System

一个基于 OpenClaw 的 Telegram 研究助手系统。

## 系统目标

将 Web3 项目研究、社交信号扫描、空投机会发现和 DeFi 数据查询整合为 Telegram 指令。

核心特点：
- Telegram 命令驱动
- Skill 模块化
- API 数据聚合
- Telegram 简报输出

## Workspace 结构

```
workspace/
├── config/
├── connectors/
├── adapters/
├── skills/
├── telegram/
└── docs/
```

## 核心模块

### config

环境变量读取与配置管理。

### connectors

外部数据接口：
- Firecrawl
- DeFiLlama
- CoinGecko
- Browser Adapter

### adapters

任务执行层：
TaskExecutor 负责调用 connectors 并返回统一数据结构。

### skills

定义 OpenClaw Skill：
- research
- x-scout
- airdrop-hunter
- defi-data

### telegram

Telegram 命令入口：
router 负责解析命令并调用 TaskExecutor。

## 支持命令

/research
/xscan
/airdrop
/defi

## 输出格式

统一 Telegram 简报风格：
- 简短
- 可转发
- 无 AI 套话

缺失数据统一标记：
```
[未找到]
[未明确]
[数据暂不可用]
```

## 环境变量

```
TELEGRAM_BOT_TOKEN
FIRECRAWL_API_KEY
COINGECKO_API_KEY
REQUEST_TIMEOUT
DEFAULT_OUTPUT_MODE
USE_MOCK_FALLBACK
```

## 当前版本

Crystal Research System v1
