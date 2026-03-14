#!/usr/bin/env python3
"""
发送 ClawFi 仓位报告到 Telegram
"""

import json
import requests
from datetime import datetime
from pathlib import Path

BASE_DIR = Path("/root/.openclaw/workspace/gh-trends")

def send_position_report():
    """发送仓位报告"""
    # 读取配置
    with open(BASE_DIR / "config.json") as f:
        config = json.load(f)
    
    bot_token = config['bot_token']
    chat_id = config['chat_id']
    
    # 生成报告
    import sys
    sys.path.insert(0, str(BASE_DIR / "scripts"))
    from clawfi_position_report import generate_report
    
    report = generate_report()
    
    print(f"📤 发送 ClawFi 仓位报告...")
    print(f"   接收者: {chat_id}")
    
    # 发送
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": report,
        "disable_web_page_preview": True
    }
    
    try:
        response = requests.post(url, json=payload, timeout=30)
        data = response.json()
        
        if data.get("ok"):
            print(f"✅ 发送成功！Message ID: {data['result']['message_id']}")
            
            # 记录日志
            with open(BASE_DIR / "logs" / "clawfi_log.txt", 'a') as f:
                f.write(f"{datetime.now().isoformat()} - 仓位报告发送成功 - MsgID: {data['result']['message_id']}\n")
            
            return True
        else:
            print(f"❌ 发送失败: {data.get('description')}")
            return False
            
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False

def main():
    print("═" * 40)
    print("  📊 ClawFi 仓位报告发送器")
    print("═" * 40)
    print()
    
    success = send_position_report()
    
    if success:
        print("\n✅ 完成！")
    else:
        print("\n❌ 失败")

if __name__ == "__main__":
    main()
