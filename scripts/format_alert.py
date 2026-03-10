#!/usr/bin/env python3
"""
format_alert.py
读取 triage 结果，格式化成 Telegram 文本消息，保存到本地文件。
"""

import argparse
import json
import os
from datetime import datetime
from pathlib import Path


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Format triage results for Telegram")
    parser.add_argument("--project", "-p", required=True, help="Project name")
    parser.add_argument("--triage-file", "-t", help="Specific triage file (auto-detect if not set)")
    parser.add_argument("--output", "-o", default="data/triage/telegram_ready.txt", help="Output file path")
    return parser.parse_args()


def find_triage_file(project_name, triage_dir="data/triage"):
    """自动查找 triage 文件"""
    pattern = f"{project_name}_triage_"
    
    if not os.path.exists(triage_dir):
        return None
    
    files = [f for f in os.listdir(triage_dir) if f.startswith(pattern) and f.endswith(".json")]
    
    if not files:
        return None
    
    files.sort(reverse=True)
    return os.path.join(triage_dir, files[0])


def load_triage(triage_path):
    """加载 triage 结果"""
    with open(triage_path, "r") as f:
        return json.load(f)


def confidence_emoji(confidence):
    """根据置信度返回 emoji"""
    emojis = {
        "needs_review": "🔴",
        "candidate": "🟡",
        "observation": "⚪"
    }
    return emojis.get(confidence, "⚪")


def format_single_alert(item, project, source="triage"):
    """格式化单条 alert"""
    emoji = confidence_emoji(item.get("confidence", "observation"))
    
    lines = [
        f"🎯 {project} | {source.upper()}",
        "",
        f"{emoji} {item.get('title', 'Untitled')}",
        f"位置: {item.get('location', 'unknown')}",
        f"置信度: {item.get('confidence', 'unknown')}",
        "",
        f"🔍 {item.get('reason', 'No description')[:80]}...",
        "",
        f"➡️ {item.get('next_step', 'Review manually')}",
        "",
        f"---",
        f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}"
    ]
    
    return "\n".join(lines)


def format_batch_alert(triage_data, project):
    """格式化批量 alert（多条合并）"""
    items = triage_data.get("triage_items", [])
    
    lines = [
        f"🎯 {project} | TRIAGE BATCH",
        f"📊 {len(items)} items need review",
        ""
    ]
    
    for item in items:
        emoji = confidence_emoji(item.get("confidence"))
        lines.append(f"{emoji} {item.get('title', 'Untitled')[:40]}...")
        lines.append(f"   📍 {item.get('location', 'unknown')}")
        lines.append("")
    
    lines.append("---")
    lines.append(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}")
    
    return "\n".join(lines)


def save_alert(alert_text, output_path):
    """保存 alert 到文件"""
    Path(os.path.dirname(output_path)).mkdir(parents=True, exist_ok=True)
    
    with open(output_path, "w") as f:
        f.write(alert_text)
    
    return output_path


def main():
    """主函数"""
    args = parse_args()
    
    print("📱 Format Alert for Telegram")
    print("-" * 40)
    
    # 1. 查找 triage 文件
    triage_file = args.triage_file or find_triage_file(args.project)
    if not triage_file or not os.path.exists(triage_file):
        print(f"❌ Triage file not found for project: {args.project}")
        return 1
    
    print(f"📄 Triage file: {triage_file}")
    
    # 2. 加载数据
    triage_data = load_triage(triage_file)
    items = triage_data.get("triage_items", [])
    
    if not items:
        print("⚠️  No items to alert")
        return 0
    
    print(f"📊 Items to format: {len(items)}")
    
    # 3. 格式化
    # 策略：needs_review 单独发送，其他批量
    needs_review = [i for i in items if i.get("confidence") == "needs_review"]
    others = [i for i in items if i.get("confidence") != "needs_review"]
    
    alerts = []
    
    # needs_review 单独 alert
    for item in needs_review:
        alert = format_single_alert(item, args.project)
        alerts.append({"type": "single", "confidence": "needs_review", "content": alert})
    
    # 其他批量 alert
    if others:
        batch_data = {"triage_items": others}
        alert = format_batch_alert(batch_data, args.project)
        alerts.append({"type": "batch", "confidence": "others", "content": alert})
    
    # 4. 保存
    output_files = []
    for i, alert in enumerate(alerts, 1):
        output_path = args.output.replace(".txt", f"_{i}.txt")
        save_alert(alert["content"], output_path)
        output_files.append(output_path)
        print(f"💾 Saved: {output_path} ({alert['confidence']})")
    
    print("-" * 40)
    print("✅ Alerts ready for sending")
    print(f"📌 Next step: Run send_telegram.py")
    
    return 0


if __name__ == "__main__":
    exit(main())
