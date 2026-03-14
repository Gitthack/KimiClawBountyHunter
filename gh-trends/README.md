# GitHub 趋势早报 - 完全独立系统

## 目录结构（与 Bounty Radar 完全分开）

```
gh-trends/
├── config.json          # 独立配置（新 bot token）
├── run.sh              # 一键运行脚本
├── scripts/
│   ├── fetch_data.py   # 获取 GitHub 数据
│   ├── generate_report.py  # 生成华语报告
│   └── send_report.py  # 发送到 Telegram
├── data/
│   ├── 2026-03-12.json      # 原始数据
│   └── 2026-03-12_report.txt # 华语报告
└── logs/
    └── send_log.txt    # 发送记录
```

## 配置

- **Bot Token**: `8760146405:AAHcrNJKnkVty44eTAkS7BpXAioxQHQrnxU`
- **Chat ID**: `5033286881`
- **语言**: 全部华语

## 运行方式

```bash
# 一键运行
cd /root/.openclaw/workspace/gh-trends
./run.sh

# 或分步运行
python3 scripts/fetch_data.py
python3 scripts/generate_report.py
python3 scripts/send_report.py
```

## 定时任务（独立）

```cron
# 每天 10:00 发送华语 GitHub 趋势早报
0 10 * * * cd /root/.openclaw/workspace/gh-trends && ./run.sh
```

## 今日测试

✅ Message ID: 397  
✅ 全部华语输出  
✅ 独立 bot token  
✅ 完全独立目录
