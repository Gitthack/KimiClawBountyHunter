#!/usr/bin/env python3
"""
Daily GitHub Trends Pipeline
每日自动获取 GitHub 趋势并发送到 Telegram

用法:
  python3 scripts/run_github_trends_daily.py
"""

import subprocess
import sys
from datetime import datetime

def run_command(cmd, description):
    """运行命令并打印状态"""
    print(f"\n{'='*60}")
    print(f"⏳ {description}")
    print(f"   Command: {cmd}")
    print('='*60)
    
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    if result.returncode == 0:
        print(f"✅ {description} - 成功")
        if result.stdout:
            print(result.stdout[-500:] if len(result.stdout) > 500 else result.stdout)
        return True
    else:
        print(f"❌ {description} - 失败")
        print(f"   Error: {result.stderr[:200]}")
        return False

def main():
    print("🌅 GitHub Trends Daily Pipeline")
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Step 1: 获取趋势数据
    if not run_command("python3 scripts/fetch_github_trends.py", "获取 GitHub 趋势数据"):
        print("⚠️  获取数据失败，尝试使用昨日数据...")
    
    # Step 2: 生成报告
    if not run_command("python3 scripts/generate_trend_report.py", "生成中文趋势报告"):
        print("❌ 生成报告失败")
        return 1
    
    # Step 3: 发送到 Telegram
    if not run_command("python3 scripts/send_trend_report.py", "发送 Telegram 报告"):
        print("❌ 发送报告失败")
        return 1
    
    print("\n" + "="*60)
    print("✅ GitHub Trends Daily Pipeline 完成!")
    print("="*60)
    return 0

if __name__ == "__main__":
    sys.exit(main())
