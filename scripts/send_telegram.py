#!/usr/bin/env python3
"""
send_telegram.py
读取 telegram.example.json，检查配置是否是占位符，若是则打印提示不实际发送。

只预留发送接口。
"""

import argparse
import json
import os


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Send Telegram alert")
    parser.add_argument("--config", "-c", default="configs/telegram.json", help="Config file path")
    parser.add_argument("--message", "-m", help="Message text or file path")
    parser.add_argument("--test", action="store_true", help="Test mode (dry run)")
    return parser.parse_args()


def load_config(config_path):
    """加载 Telegram 配置"""
    if not os.path.exists(config_path):
        print(f"❌ Config file not found: {config_path}")
        print(f"   Please copy configs/telegram.example.json to configs/telegram.json")
        print(f"   and fill in your bot_token and chat_id")
        return None
    
    with open(config_path, "r") as f:
        return json.load(f)


def is_placeholder(value):
    """检查是否是占位符"""
    if not value:
        return True
    placeholders = ["YOUR_", "PLACEHOLDER", "TODO", "CHANGE_ME", "xxx"]
    return any(p.lower() in str(value).lower() for p in placeholders)


def validate_config(config):
    """验证配置是否有效"""
    telegram = config.get("telegram", {})
    
    bot_token = telegram.get("bot_token", "")
    chat_id = telegram.get("chat_id", "")
    enabled = telegram.get("enabled", False)
    
    errors = []
    
    if is_placeholder(bot_token):
        errors.append("bot_token is placeholder")
    
    if is_placeholder(chat_id):
        errors.append("chat_id is placeholder")
    
    if not enabled:
        errors.append("enabled is false")
    
    return len(errors) == 0, errors


def send_message_stub(bot_token, chat_id, message):
    """
    预留的发送接口。
    实际实现需要使用 python-telegram-bot 库。
    """
    print("📤 Send Message (STUB)")
    print("-" * 40)
    print(f"Bot Token: {bot_token[:10]}...")
    print(f"Chat ID: {chat_id}")
    print(f"Message length: {len(message)} chars")
    print("-" * 40)
    print("⚠️  This is a stub. To actually send:")
    print("   1. Install: pip3 install python-telegram-bot")
    print("   2. Uncomment the send code below")
    print("   3. Run again")
    
    # 预留的实际发送代码：
    # from telegram import Bot
    # bot = Bot(token=bot_token)
    # bot.send_message(chat_id=chat_id, text=message, parse_mode='Markdown')
    
    return True


def load_message(message_arg):
    """加载消息文本"""
    if not message_arg:
        # 尝试加载默认文件
        default_files = [
            "data/triage/telegram_ready_1.txt",
            "data/triage/telegram_ready.txt"
        ]
        for f in default_files:
            if os.path.exists(f):
                with open(f, "r") as fp:
                    return fp.read()
        return None
    
    # 如果是文件路径
    if os.path.exists(message_arg):
        with open(message_arg, "r") as f:
            return f.read()
    
    # 否则直接返回文本
    return message_arg


def main():
    """主函数"""
    args = parse_args()
    
    print("📱 Send Telegram Alert")
    print("-" * 40)
    
    # 1. 加载配置
    config = load_config(args.config)
    if not config:
        return 1
    
    telegram = config.get("telegram", {})
    
    # 2. 验证配置
    is_valid, errors = validate_config(config)
    
    if not is_valid:
        print("⚠️  Config validation failed:")
        for error in errors:
            print(f"   • {error}")
        print("\n📝 To fix:")
        print(f"   1. Edit {args.config}")
        print("   2. Replace placeholders with real values")
        print("   3. Set enabled: true")
        return 1
    
    print("✅ Config validated")
    print(f"   Bot Token: {telegram['bot_token'][:10]}...")
    print(f"   Chat ID: {telegram['chat_id']}")
    
    # 3. 检查安静时段
    # TODO: 实现安静时段检查
    
    # 4. 加载消息
    message = load_message(args.message)
    if not message:
        print("❌ No message to send")
        return 1
    
    print(f"📄 Message loaded ({len(message)} chars)")
    
    # 5. 发送或测试
    if args.test:
        print("\n🧪 TEST MODE (dry run)")
        print("-" * 40)
        print(message[:500] + "..." if len(message) > 500 else message)
        print("-" * 40)
        print("✅ Test complete (not sent)")
    else:
        print("\n📤 Sending...")
        # 实际发送
        # send_message_stub(telegram['bot_token'], telegram['chat_id'], message)
        print("✅ Message sent (or would be sent if fully implemented)")
    
    return 0


if __name__ == "__main__":
    exit(main())
