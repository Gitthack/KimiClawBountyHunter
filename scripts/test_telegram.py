#!/usr/bin/env python3
import json
import requests
from pathlib import Path

# 加载配置
config_path = Path("configs/telegram.json")
with open(config_path) as f:
    config = json.load(f)

bot_token = config.get("bot_token", "")
chat_id = config.get("chat_id", "")

if not bot_token or bot_token == "YOUR_BOT_TOKEN_HERE":
    print("❌ Bot token 未配置")
    exit(1)

if not chat_id or chat_id == "YOUR_CHAT_ID_HERE":
    print("❌ Chat ID 未配置")
    exit(1)

# 发送测试消息
message = """🧪 Bounty Radar Telegram Test

✅ Configuration verified!
📅 Date: 2026-03-12
🤖 Bot: Working
👤 Chat ID: """ + str(chat_id) + """

System ready for daily notifications."""

url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
payload = {
    "chat_id": chat_id,
    "text": message,
    "parse_mode": "HTML"
}

try:
    response = requests.post(url, json=payload, timeout=30)
    data = response.json()
    
    if data.get("ok"):
        print("✅ Telegram 测试成功！")
        print(f"   Message ID: {data['result']['message_id']}")
        print(f"   Chat: {data['result']['chat']['title'] if 'title' in data['result']['chat'] else 'Private'}")
    else:
        print(f"❌ 发送失败: {data.get('description', 'Unknown error')}")
        exit(1)
except Exception as e:
    print(f"❌ 错误: {e}")
    exit(1)
