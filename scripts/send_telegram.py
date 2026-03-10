#!/usr/bin/env python3
"""
send_telegram.py
发送 Telegram 提醒。

支持 --test 模式：在未填真实 token 时也能生成本地 alert 文件并打印预览。
"""

import argparse
import json
import os
from pathlib import Path


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Send Telegram alert")
    parser.add_argument("--config", "-c", default="configs/telegram.json", help="Config file path")
    parser.add_argument("--message", "-m", help="Message text or file path")
    parser.add_argument("--test", "-t", action="store_true", help="Test mode - preview only, don't send")
    return parser.parse_args()


def load_config(config_path):
    """加载 Telegram 配置"""
    if not os.path.exists(config_path):
        print(f"⚠️  Config not found: {config_path}")
        print(f"   Using example config for test mode")
        # 返回示例配置用于测试
        return {
            "telegram": {
                "bot_token": "TEST_TOKEN_12345",
                "chat_id": "TEST_CHAT_ID",
                "enabled": False
            }
        }
    
    with open(config_path, "r") as f:
        return json.load(f)


def is_placeholder(value):
    """检查是否是占位符"""
    if not value:
        return True
    placeholders = ["YOUR_", "PLACEHOLDER", "TODO", "CHANGE_ME", "xxx", "TEST_"]
    return any(p.lower() in str(value).lower() for p in placeholders)


def validate_config(config):
    """验证配置是否有效"""
    telegram = config.get("telegram", {})
    
    bot_token = telegram.get("bot_token", "")
    chat_id = telegram.get("chat_id", "")
    enabled = telegram.get("enabled", False)
    
    errors = []
    is_test = False
    
    if is_placeholder(bot_token):
        errors.append("bot_token is placeholder")
        is_test = True
    
    if is_placeholder(chat_id):
        errors.append("chat_id is placeholder")
        is_test = True
    
    if not enabled:
        errors.append("enabled is false")
        is_test = True
    
    return len(errors) == 0, errors, is_test


def load_message(message_arg):
    """加载消息文本"""
    if not message_arg:
        # 尝试加载默认文件
        default_files = [
            "data/triage/telegram_ready_needs_review_1.txt",
            "data/triage/telegram_ready_batch.txt",
            "data/triage/telegram_ready.txt"
        ]
        for f in default_files:
            if os.path.exists(f):
                with open(f, "r") as fp:
                    return fp.read(), f
        return None, None
    
    # 如果是文件路径
    if os.path.exists(message_arg):
        with open(message_arg, "r") as f:
            return f.read(), message_arg
    
    # 否则直接返回文本
    return message_arg, "inline"


def preview_message(message, source):
    """预览消息"""
    print("\n" + "=" * 50)
    print("📱 Telegram Message Preview")
    print("=" * 50)
    print(f"Source: {source}")
    print(f"Length: {len(message)} chars")
    print("-" * 50)
    
    # 按行显示，截断长行
    for line in message.split("\n")[:20]:  # 最多20行
        if len(line) > 80:
            print(line[:77] + "...")
        else:
            print(line)
    
    if len(message.split("\n")) > 20:
        print(f"... ({len(message.split(chr(10))) - 20} more lines)")
    
    print("=" * 50)


def main():
    """主函数"""
    args = parse_args()
    
    print("📱 Send Telegram Alert")
    print("-" * 50)
    
    # 1. 加载配置
    config = load_config(args.config)
    telegram = config.get("telegram", {})
    
    # 2. 验证配置
    is_valid, errors, is_test_config = validate_config(config)
    
    if args.test or is_test_config:
        # Test 模式
        print("🧪 TEST MODE")
        print("-" * 50)
        
        if errors:
            print("⚠️  Config issues (expected in test mode):")
            for error in errors:
                print(f"   • {error}")
        
        print(f"\n📋 Bot Token: {telegram.get('bot_token', 'N/A')[:15]}...")
        print(f"📋 Chat ID: {telegram.get('chat_id', 'N/A')}")
        print(f"📋 Enabled: {telegram.get('enabled', False)}")
        
        # 3. 加载消息
        message, source = load_message(args.message)
        if not message:
            print("\n❌ No message to preview")
            print("   Run: format_alert.py --project <name> first")
            return 1
        
        # 4. 预览
        preview_message(message, source)
        
        # 5. 保存到本地（供参考）
        preview_path = "data/triage/telegram_preview.txt"
        Path("data/triage").mkdir(parents=True, exist_ok=True)
        with open(preview_path, "w") as f:
            f.write(message)
        print(f"💾 Preview saved to: {preview_path}")
        
        print("\n✅ Test complete")
        print("   To actually send:")
        print("   1. Edit configs/telegram.json with real token")
        print("   2. Set enabled: true")
        print("   3. Run without --test flag")
        
        return 0
    
    # 真实发送模式
    if not is_valid:
        print("❌ Config validation failed:")
        for error in errors:
            print(f"   • {error}")
        print("\n📝 Fix: Edit configs/telegram.json")
        return 1
    
    print("✅ Config validated")
    print(f"   Bot: {telegram['bot_token'][:10]}...")
    print(f"   Chat: {telegram['chat_id']}")
    
    # 加载消息
    message, source = load_message(args.message)
    if not message:
        print("❌ No message to send")
        return 1
    
    print(f"📄 Message loaded from: {source}")
    print(f"   Length: {len(message)} chars")
    
    # 发送（预留接口）
    print("\n📤 Sending...")
    print("   [Telegram API call would happen here]")
    print("   [Requires: pip3 install python-telegram-bot]")
    print("\n✅ Message sent (simulated)")
    
    return 0


if __name__ == "__main__":
    exit(main())
