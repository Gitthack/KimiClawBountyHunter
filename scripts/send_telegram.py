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
    return parser.parse_args()


def load_config(config_path):
    """加载 Telegram 配置"""
    if not os.path.exists(config_path):
        return None
    
    with open(config_path, "r") as f:
        return json.load(f)


def is_placeholder(value):
    """检查是否是占位符"""
    if not value:
        return True
    placeholders = ["YOUR_", "PLACEHOLDER", "TODO", "CHANGE_ME", "xxx", "example"]
    return any(p.lower() in str(value).lower() for p in placeholders)


def validate_config(config, args):
    """验证配置，返回 (is_valid, errors, is_placeholder_mode)"""
    telegram = config.get("telegram", {})
    
    bot_token = telegram.get("bot_token", "")
    chat_id = telegram.get("chat_id", "")
    enabled = telegram.get("enabled", False)
    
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
    elif not chat_id.lstrip('-').isdigit():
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


def send_real_message(bot_token, chat_id, message):
    """真实发送 Telegram 消息"""
    try:
        # 尝试导入 telegram 库
        try:
            from telegram import Bot
        except ImportError:
            print("❌ python-telegram-bot not installed")
            print("   Run: pip3 install python-telegram-bot")
            return False
        
        # 发送消息
        bot = Bot(token=bot_token)
        sent_message = bot.send_message(
            chat_id=chat_id,
            text=message,
            parse_mode=None,  # 纯文本模式，避免格式问题
            disable_web_page_preview=True
        )
        
        return True, sent_message.message_id
        
    except Exception as e:
        print(f"❌ Failed to send: {e}")
        return False, None


def load_message(message_arg):
    """加载消息文本"""
    if not message_arg:
        # 自动查找消息文件
        search_paths = [
            "data/triage/telegram_ready_needs_review_1.txt",
            "data/triage/telegram_ready_1.txt",
            "data/triage/telegram_ready_batch.txt",
            "data/triage/telegram_ready.txt"
        ]
        for path in search_paths:
            if os.path.exists(path):
                with open(path, "r") as f:
                    return f.read(), path
        return None, None
    
    # 如果是文件路径
    if os.path.exists(message_arg):
        with open(message_arg, "r") as f:
            return f.read(), message_arg
    
    # 否则作为消息内容
    return message_arg, "inline"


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
    
    telegram = config.get("telegram", {})
    
    # 2. 验证配置
    is_valid, errors, is_placeholder_mode = validate_config(config, args)
    
    # 3. Test 模式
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
        
        # 加载并预览消息
        message, source = load_message(args.message)
        if message:
            print(f"\n📄 Message preview (from: {source}):")
            print("-" * 50)
            lines = message.split('\n')[:15]
            for line in lines:
                print(line[:80])
            if len(message.split('\n')) > 15:
                print(f"... ({len(message.split(chr(10))) - 15} more lines)")
        else:
            print("\n⚠️  No message found to preview")
        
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
    
    # 加载消息
    message, source = load_message(args.message)
    if not message:
        print("❌ No message to send")
        print("   Run: format_alert.py --project <name> first")
        return 1
    
    print(f"📄 Message loaded: {source}")
    print(f"   Length: {len(message)} chars")
    
    # 显示预览
    print("\n📝 Message preview:")
    print("-" * 50)
    preview_lines = message.split('\n')[:10]
    for line in preview_lines:
        print(line[:80] if len(line) > 80 else line)
    if len(message.split('\n')) > 10:
        print(f"... ({len(message.split(chr(10))) - 10} more lines)")
    print("-" * 50)
    
    # 5. 安全确认
    if not confirm_send():
        print("❌ Cancelled by user")
        return 1
    
    # 6. 执行发送
    print("\n📤 Sending to Telegram...")
    success, message_id = send_real_message(telegram['bot_token'], telegram['chat_id'], message)
    
    if success:
        print(f"✅ Message sent! ID: {message_id}")
        
        # 保存副本
        saved_path = save_sent_message(message, source)
        print(f"💾 Saved copy: {saved_path}")
        
        # 显示完整预览
        print("\n📋 Sent message:")
        print("=" * 50)
        print(message)
        print("=" * 50)
        
        return 0
    else:
        print("❌ Failed to send")
        return 1


if __name__ == "__main__":
    exit(main())
