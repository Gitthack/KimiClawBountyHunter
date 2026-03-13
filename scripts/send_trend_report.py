#!/usr/bin/env python3
"""
Send GitHub Trends Report to Telegram
使用新的中文格式发送
"""

import json
import requests
from datetime import datetime
from pathlib import Path

def load_config():
    """加载 Telegram 配置"""
    config_path = Path("configs/telegram.json")
    with open(config_path) as f:
        return json.load(f)

def send_telegram_message(bot_token, chat_id, message):
    """发送 Telegram 消息"""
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
            print(f"✅ 消息已发送 (Message ID: {data['result']['message_id']})")
            return True
        else:
            print(f"❌ 发送失败: {data.get('description', 'Unknown error')}")
            return False
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False

def main():
    today = datetime.now().strftime('%Y-%m-%d')
    
    # 优先使用新的 txt 格式报告
    report_file = Path("data/trends") / f"{today}_report.txt"
    
    # 回退到 md 格式
    if not report_file.exists():
        report_file = Path("data/trends") / f"{today}_report.md"
    
    if not report_file.exists():
        print(f"❌ 报告文件不存在: {report_file}")
        print("请先运行: python3 scripts/generate_trend_report.py")
        return False
    
    # 读取报告（UTF-8 编码支持中文）
    with open(report_file, 'r', encoding='utf-8') as f:
        report_text = f.read()
    
    # 加载配置
    config = load_config()
    bot_token = config.get('bot_token')
    chat_id = config.get('chat_id')
    
    if not bot_token or bot_token == "YOUR_BOT_TOKEN_HERE":
        print("❌ Bot token 未配置")
        return False
    
    print("📤 发送 GitHub Trends 报告到 Telegram...")
    print(f"   Chat ID: {chat_id}")
    print(f"   报告长度: {len(report_text)} 字符")
    
    # 发送消息
    send_telegram_message(bot_token, chat_id, report_text)
    
    return True

if __name__ == "__main__":
    main()
