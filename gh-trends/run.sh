#!/bin/bash
# GitHub 趋势早报 - 一键运行
cd /root/.openclaw/workspace/gh-trends

echo "═" >&2
echo "  🔥 GitHub 趋势早报 - 开始运行" >&2
echo "═" >&2
echo "" >&2

# 1. 获取数据
echo "📥 步骤 1: 获取 GitHub 数据..." >&2
python3 scripts/fetch_data.py

# 2. 生成报告
echo "" >&2
echo "📝 步骤 2: 生成华语报告..." >&2
python3 scripts/generate_report.py

# 3. 发送 Telegram
echo "" >&2
echo "📤 步骤 3: 发送到 Telegram..." >&2
python3 scripts/send_report.py

echo "" >&2
echo "═" >&2
echo "  ✅ 全部完成！" >&2
echo "═" >&2
