#!/usr/bin/env python3
"""
发送华语 GitHub Trends 报告到 Telegram
"""

import json
import requests
from datetime import datetime
from pathlib import Path

def send_report():
    # 加载配置
    with open("configs/telegram.json") as f:
        config = json.load(f)
    
    bot_token = config['bot_token']
    chat_id = config['chat_id']
    
    # 读取华语报告
    today = datetime.now().strftime('%Y-%m-%d')
    report_file = Path("data/trends") / f"{today}_report_cn.md"
    
    if not report_file.exists():
        print(f"❌ 报告不存在: {report_file}")
        return False
    
    with open(report_file) as f:
        message = f.read()
    
    # 发送到 Telegram
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }
    
    try:
        response = requests.post(url, json=payload, timeout=30)
        data = response.json()
        
        if data.get("ok"):
            print(f"✅ 华语报告已发送 (Message ID: {data['result']['message_id']})")
            return True
        else:
            print(f"❌ 发送失败: {data.get('description')}")
            return False
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False

if __name__ == "__main__":
    send_report()
