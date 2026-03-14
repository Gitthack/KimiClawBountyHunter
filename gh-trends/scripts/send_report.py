#!/usr/bin/env python3
"""
发送华语报告到 Telegram
纯文本格式（避免 HTML 解析错误）
"""

import json
import requests
from datetime import datetime
from pathlib import Path

BASE_DIR = Path("/root/.openclaw/workspace/gh-trends")

def send_report():
    """发送报告"""
    # 读取配置
    with open(BASE_DIR / "config.json") as f:
        config = json.load(f)
    
    bot_token = config['bot_token']
    chat_id = config['chat_id']
    
    # 读取报告
    today = datetime.now().strftime("%Y-%m-%d")
    report_file = BASE_DIR / "data" / f"{today}_report.txt"
    
    if not report_file.exists():
        print(f"❌ 报告不存在: {report_file}")
        return False
    
    with open(report_file, encoding='utf-8') as f:
        message = f.read()
    
    print(f"📤 正在发送到 Telegram...")
    print(f"   接收者: {chat_id}")
    
    # 发送（纯文本模式，不使用 HTML）
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message,
        "disable_web_page_preview": True
    }
    
    try:
        response = requests.post(url, json=payload, timeout=30)
        data = response.json()
        
        if data.get("ok"):
            print(f"✅ 发送成功！Message ID: {data['result']['message_id']}")
            
            # 记录日志
            log_dir = BASE_DIR / "logs"
            log_dir.mkdir(exist_ok=True)
            with open(log_dir / "send_log.txt", 'a') as f:
                f.write(f"{datetime.now().isoformat()} - 成功 - MsgID: {data['result']['message_id']}\n")
            
            return True
        else:
            print(f"❌ 发送失败: {data.get('description', '未知错误')}")
            return False
            
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False

def main():
    print("═" * 50)
    print("  📤 Telegram 发送器")
    print("═" * 50)
    print()
    
    success = send_report()
    
    if success:
        print("\n✅ 完成！请检查 Telegram")
    else:
        print("\n❌ 发送失败")
    
    return success

if __name__ == "__main__":
    main()
