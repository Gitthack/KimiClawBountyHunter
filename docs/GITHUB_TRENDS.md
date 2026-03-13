# Daily GitHub Trends Report

独立功能：每日 GitHub 趋势早报（与 Bounty Radar Phase 系统无关）

## 功能说明

每天 10:00 自动获取 GitHub 趋势，发送 Telegram 早报。

## 包含内容

- 🔥 热门 Solidity 项目
- 🛡️ 安全工具 & 审计框架  
- 💰 DeFi 相关项目
- 🆕 24h 内新创建的项目
- 🎯 Bounty 机会提醒

## 脚本

| 脚本 | 功能 |
|------|------|
| `scripts/fetch_github_trends.py` | 获取 GitHub API 数据 |
| `scripts/generate_trend_report.py` | 生成格式化报告 |
| `scripts/send_trend_report.py` | 发送到 Telegram |

## 数据位置

```
data/trends/
├── 2026-03-12.json          # 原始 API 数据
└── 2026-03-12_report.md     # 格式化报告
```

## 定时任务

```cron
# 每天 10:00 发送 GitHub Trends 早报
0 10 * * * cd /root/.openclaw/workspace && python3 scripts/fetch_github_trends.py && python3 scripts/generate_trend_report.py && python3 scripts/send_trend_report.py
```

## 手动运行

```bash
# 获取数据
python3 scripts/fetch_github_trends.py

# 生成报告
python3 scripts/generate_trend_report.py

# 发送 Telegram
python3 scripts/send_trend_report.py

# 一键执行全部
python3 scripts/fetch_github_trends.py && python3 scripts/generate_trend_report.py && python3 scripts/send_trend_report.py
```

## 今日测试报告

已发送测试报告到 Telegram (Message ID: 12)

包含真实数据：
- OpenZeppelin (⭐ 27,030)
- WTF-Solidity (⭐ 13,904)
- DeFiHackLabs (⭐ 6,448)
- 等 30 个 repositories

## 状态

✅ 功能已完成并测试  
✅ 定时任务已配置  
✅ 明日 10:00 开始自动发送
