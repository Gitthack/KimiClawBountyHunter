#!/usr/bin/env python3
"""
send_telegram.py
发送 Telegram 提醒。

支持真实发送和 --test 模式。
"""

import argparse
import json
import os
import sys
from pathlib import Path


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Send Telegram alert")
    parser.add_argument("--config", "-c", default="configs/telegram.json", help="Config file path")
    parser.add_argument("--message", "-m", help="Message file path (auto-detect if not set)")
    parser.add_argument("--test", "-t", action="store_true", help="Test mode - preview only, don't send")
    parser.add_argument("--test-send", action="store_true", help="Send a test message to verify setup")
    parser.add_argument("--yes", "-y", action="store_true", help="Skip confirmation and send immediately (for automation)")
    return parser.parse_args()


def load_config(config_path):
    """加载 Telegram 配置"""
    if not os.path.exists(config_path):
        return None
    
    with open(config_path, "r") as f:
        config = json.load(f)
    
    # 调试输出
    print(f"🔍 Config loaded from: {config_path}")
    print(f"   Keys: {list(config.keys())}")
    
    return config


def is_placeholder(value):
    """检查是否是占位符"""
    if not value:
        return True
    placeholders = ["YOUR_", "PLACEHOLDER", "TODO", "CHANGE_ME", "xxx", "example"]
    return any(p.lower() in str(value).lower() for p in placeholders)


def validate_config(config, args):
    """验证配置，返回 (is_valid, errors, is_placeholder_mode)"""
    # 支持嵌套和扁平两种配置格式
    if "telegram" in config:
        telegram = config.get("telegram", {})
    else:
        telegram = config  # 扁平格式
    
    bot_token = telegram.get("bot_token", "")
    chat_id = telegram.get("chat_id", "")
    enabled = telegram.get("enabled", False)
    
    # 调试输出
    print(f"   bot_token loaded: {bool(bot_token)} (len={len(bot_token) if bot_token else 0})")
    print(f"   chat_id loaded: {bool(chat_id)} (value={chat_id})")
    print(f"   enabled: {enabled}")
    
    errors = []
    is_placeholder_mode = False
    
    if is_placeholder(bot_token):
        errors.append("bot_token is placeholder (e.g., YOUR_BOT_TOKEN_HERE)")
        is_placeholder_mode = True
    elif len(bot_token) < 30:
        errors.append(f"bot_token looks invalid (length: {len(bot_token)})")
    
    if is_placeholder(chat_id):
        errors.append("chat_id is placeholder (e.g., YOUR_CHAT_ID_HERE)")
        is_placeholder_mode = True
    elif not str(chat_id).lstrip('-').isdigit():
        errors.append(f"chat_id should be numeric (got: {chat_id})")
    
    if not enabled:
        errors.append("enabled is false")
    
    # 如果是 test 模式，忽略错误
    if args.test:
        return True, [], is_placeholder_mode
    
    return len(errors) == 0, errors, is_placeholder_mode


def confirm_send():
    """发送前确认"""
    print("\n⚠️  SECURITY CHECK")
    print("-" * 50)
    print("You are about to send a REAL Telegram message.")
    print("This will use your actual bot token and chat ID.")
    print()
    
    try:
        response = input("Proceed with sending? [yes/no]: ").strip().lower()
        return response in ["yes", "y"]
    except (EOFError, KeyboardInterrupt):
        print("\n❌ Cancelled")
        return False


def send_via_requests(bot_token, chat_id, message):
    """使用 requests 发送 Telegram 消息"""
    try:
        import requests
        
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        payload = {
            "chat_id": chat_id,
            "text": message,
            "parse_mode": "HTML",
            "disable_web_page_preview": True
        }
        
        print(f"   HTTP POST: {url[:50]}...")
        response = requests.post(url, json=payload, timeout=30)
        
        print(f"   HTTP Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get("ok"):
                message_id = data["result"].get("message_id")
                return True, message_id
            else:
                print(f"   Telegram API Error: {data.get('description')}")
                return False, None
        else:
            print(f"   Response: {response.text[:200]}")
            return False, None
            
    except ImportError:
        print("❌ requests library not installed")
        print("   Run: pip3 install requests")
        return False, None
    except Exception as e:
        print(f"❌ HTTP Error: {e}")
        return False, None


def send_real_message(bot_token, chat_id, message):
    """真实发送 Telegram 消息"""
    # 优先使用 requests (更轻量)
    success, message_id = send_via_requests(bot_token, chat_id, message)
    if success:
        return True, message_id
    
    # 回退到 python-telegram-bot
    print("   Trying python-telegram-bot fallback...")
    try:
        from telegram import Bot
        
        bot = Bot(token=bot_token)
        sent_message = bot.send_message(
            chat_id=chat_id,
            text=message,
            parse_mode=None,
            disable_web_page_preview=True
        )
        
        return True, sent_message.message_id
        
    except ImportError:
        print("❌ python-telegram-bot not installed")
        return False, None
    except Exception as e:
        print(f"❌ Failed to send: {e}")
        return False, None


def load_messages(message_arg):
    """加载所有消息文本（支持多个 finding 文件）"""
    messages = []
    
    if not message_arg:
        # 自动查找所有 needs_review 消息文件
        import glob
        pattern = "data/triage/telegram_ready_needs_review_*.txt"
        files = sorted(glob.glob(pattern))
        
        if files:
            for path in files:
                with open(path, "r") as f:
                    messages.append((f.read(), path))
            return messages
        
        # 回退到旧模式
        search_paths = [
            "data/triage/telegram_ready_1.txt",
            "data/triage/telegram_ready_batch.txt",
            "data/triage/telegram_ready.txt"
        ]
        for path in search_paths:
            if os.path.exists(path):
                with open(path, "r") as f:
                    return [(f.read(), path)]
        return []
    
    # 如果是文件路径
    if os.path.exists(message_arg):
        with open(message_arg, "r") as f:
            return [(f.read(), message_arg)]
    
    # 否则作为消息内容
    return [(message_arg, "inline")]


def save_sent_message(message, source):
    """保存已发送的消息副本"""
    sent_dir = "data/triage/sent"
    Path(sent_dir).mkdir(parents=True, exist_ok=True)
    
    from datetime import datetime
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"sent_{timestamp}.txt"
    filepath = os.path.join(sent_dir, filename)
    
    with open(filepath, "w") as f:
        f.write(f"Source: {source}\n")
        f.write(f"Sent: {datetime.now().isoformat()}\n")
        f.write("-" * 50 + "\n")
        f.write(message)
    
    return filepath


def main():
    """主函数"""
    args = parse_args()
    
    print("📱 Send Telegram Alert")
    print("-" * 50)
    
    # 1. 加载配置
    config = load_config(args.config)
    if not config:
        print(f"❌ Config not found: {args.config}")
        print(f"   Copy example: cp configs/telegram.example.json configs/telegram.json")
        return 1
    
    # 支持嵌套和扁平两种配置格式
    telegram = config.get("telegram", config) if "telegram" in config else config
    
    # 2. 验证配置
    is_valid, errors, is_placeholder_mode = validate_config(config, args)
    
    # 3. Test-send 模式 - 发送测试消息
    if args.test_send:
        print("🧪 TEST SEND MODE")
        print("-" * 50)
        
        if not is_valid:
            print("❌ Config validation failed:")
            for error in errors:
                print(f"   • {error}")
            return 1
        
        test_message = "<b>🎯 Bounty Radar Test Message</b>\n\nIf you receive this, Telegram notifications are working correctly!"
        
        print("📤 Sending test message...")
        print(f"   Bot: {telegram['bot_token'][:10]}...{telegram['bot_token'][-5:]}")
        print(f"   Chat: {telegram['chat_id']}")
        print(f"   Message length: {len(test_message)} chars")
        
        success, message_id = send_via_requests(telegram['bot_token'], telegram['chat_id'], test_message)
        
        if success:
            print(f"✅ Test message sent! ID: {message_id}")
            return 0
        else:
            print("❌ Failed to send test message")
            return 1
    
    # 4. Test 模式 - 仅预览
    if args.test:
        print("🧪 TEST MODE (preview only)")
        print("-" * 50)
        
        if is_placeholder_mode:
            print("⚠️  Using placeholder config (expected in test mode)")
        else:
            print("✅ Config looks valid")
        
        print(f"   Bot Token: {telegram.get('bot_token', 'N/A')[:15]}...")
        print(f"   Chat ID: {telegram.get('chat_id', 'N/A')}")
        print(f"   Enabled: {telegram.get('enabled', False)}")
        
        # 加载并预览所有消息
        messages = load_messages(args.message)
        if messages:
            print(f"\n📄 Found {len(messages)} message(s) to send:")
            for i, (msg, source) in enumerate(messages, 1):
                print(f"\n--- Message {i}/{len(messages)} (from: {source}) ---")
                lines = msg.split('\n')[:10]
                for line in lines:
                    print(line[:80])
                if len(msg.split('\n')) > 10:
                    print(f"... ({len(msg.split(chr(10))) - 10} more lines)")
        else:
            print("\n⚠️  No messages found to preview")
        
        print("\n✅ Test complete (not sent)")
        return 0
    
    # 4. 真实发送模式
    if not is_valid:
        print("❌ Config validation failed:")
        for error in errors:
            print(f"   • {error}")
        print()
        print("📝 To fix:")
        print(f"   1. Edit {args.config}")
        print("   2. Set real bot_token from @BotFather")
        print("   3. Set real chat_id from @userinfobot")
        print("   4. Set enabled: true")
        print("   5. Run again without --test")
        return 1
    
    # 配置有效，显示确认信息
    print("✅ Config validated")
    print(f"   Bot Token: {telegram['bot_token'][:10]}...{telegram['bot_token'][-5:]}")
    print(f"   Chat ID: {telegram['chat_id']}")
    
    # 加载所有消息
    messages = load_messages(args.message)
    if not messages:
        print("❌ No messages to send")
        print("   Run: format_alert.py --project <name> first")
        return 1
    
    print(f"📄 Found {len(messages)} message(s) to send")
    
    # 显示预览（第一条）
    first_msg, first_source = messages[0]
    print(f"\n📝 Preview (Message 1/{len(messages)} from {first_source}):")
    print("-" * 50)
    preview_lines = first_msg.split('\n')[:5]
    for line in preview_lines:
        print(line[:80] if len(line) > 80 else line)
    if len(first_msg.split('\n')) > 5:
        print(f"... ({len(first_msg.split(chr(10))) - 5} more lines)")
    print("-" * 50)
    
    # 5. 安全确认（自动化模式跳过）
    if args.yes:
        print("\n⚡ Auto-send mode enabled (--yes)")
    elif not confirm_send():
        print("❌ Cancelled by user")
        return 1
    
    # 6. 执行发送（所有消息）
    print(f"\n📤 Sending {len(messages)} message(s) to Telegram...")
    success_count = 0
    
    for i, (message, source) in enumerate(messages, 1):
        print(f"\n[{i}/{len(messages)}] Sending from {source}...")
        success, message_id = send_real_message(telegram['bot_token'], telegram['chat_id'], message)
        
        if success:
            print(f"   ✅ Message sent! ID: {message_id}")
            saved_path = save_sent_message(message, source)
            print(f"   💾 Saved copy: {saved_path}")
            success_count += 1
        else:
            print(f"   ❌ Failed to send")
    
    # 总结
    print("\n" + "=" * 50)
    print(f"📊 Send Summary: {success_count}/{len(messages)} messages sent")
    print("=" * 50)
    
    return 0 if success_count == len(messages) else 1


if __name__ == "__main__":
    exit(main())
