#!/usr/bin/env python3
"""
format_alert.py
读取 triage 结果，格式化成 Telegram 文本消息，保存到本地文件。

支持 --test 模式，无需真实配置即可生成本地 alert 文件并预览。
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
    parser.add_argument("--test", action="store_true", help="Test mode - show preview without sending")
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
        data = json.load(f)
    
    # 过滤掉 deprioritized 或 known_noise 的 items
    items = data.get("triage_items", [])
    filtered_items = [
        item for item in items
        if item.get("status") != "known_noise" and not item.get("deprioritized", False)
    ]
    
    # 更新 stats
    data["triage_items"] = filtered_items
    data["stats"]["deprioritized_count"] = len(items) - len(filtered_items)
    
    return data


def confidence_emoji(confidence):
    """根据置信度返回 emoji"""
    emojis = {
        "needs_review": "🔴",
        "candidate": "🟡",
        "observation": "⚪"
    }
    return emojis.get(confidence, "⚪")


def format_single_alert(item, project):
    """格式化单条 alert - 简洁低噪音风格"""
    emoji = confidence_emoji(item.get("confidence", "observation"))
    confidence = item.get("confidence", "unknown")
    
    # 提取关键信息
    title = item.get("title", "Untitled")
    location = item.get("location", "unknown")
    quick_judge = item.get("quick_judge", "CHECK")
    reason = item.get("reason", "No description")
    
    # 精简原因（只取第一行）
    short_reason = reason.split("\n")[0][:80]
    if len(short_reason) > 80:
        short_reason = short_reason[:77] + "..."
    
    lines = [
        f"{emoji} [{project}] {confidence.upper()}",
        "",
        f"📍 {title[:70]}{'...' if len(title) > 70 else ''}",
        f"   位置: {location}",
        "",
        f"🔍 {short_reason}",
        "",
        f"👉 快速判断: {quick_judge}",
        "",
        f"⏰ {datetime.now().strftime('%m-%d %H:%M')}"
    ]
    
    return "\n".join(lines)


def format_batch_alert(triage_items, project):
    """格式化多条 alert 为摘要"""
    needs_review = [i for i in triage_items if i.get("confidence") == "needs_review"]
    candidates = [i for i in triage_items if i.get("confidence") == "candidate"]
    
    lines = [
        f"🎯 [{project}] Triage Summary",
        f"📊 {len(triage_items)} items | 🔴{len(needs_review)} 🟡{len(candidates)}",
        ""
    ]
    
    for rank, item in enumerate(triage_items[:3], 1):
        emoji = confidence_emoji(item.get("confidence"))
        title = item.get("title", "Untitled")[:40]
        location = item.get("location", "unknown")
        lines.append(f"{rank}. {emoji} {title}...")
        lines.append(f"   📍 {location}")
    
    if len(triage_items) > 3:
        lines.append(f"   ... and {len(triage_items) - 3} more")
    
    lines.append("")
    lines.append(f"⏰ {datetime.now().strftime('%m-%d %H:%M')}")
    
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
    print("-" * 50)
    
    # 1. 查找 triage 文件
    triage_file = args.triage_file or find_triage_file(args.project)
    if not triage_file or not os.path.exists(triage_file):
        print(f"❌ Triage file not found for project: {args.project}")
        print(f"   Run: triage_findings.py --project {args.project}")
        return 1
    
    print(f"📄 Triage file: {triage_file}")
    
    # 2. 加载数据
    triage_data = load_triage(triage_file)
    all_items = triage_data.get("triage_items", [])
    stats = triage_data.get("stats", {})
    
    # 过滤掉 known_noise 和 deprioritized 的 items
    items = []
    filtered_count = 0
    for item in all_items:
        confidence = item.get("confidence", "")
        status = item.get("status", "")
        is_deprioritized = item.get("deprioritized", False)
        
        # 跳过 known_noise、deprioritized、或 validation_status 为 likely_false_positive
        if (confidence == "known_noise" or 
            status == "known_noise" or 
            is_deprioritized or
            item.get("validation_status") == "likely_false_positive"):
            filtered_count += 1
            continue
        items.append(item)
    
    if filtered_count > 0:
        print(f"🚫 Filtered {filtered_count} known noise/deprioritized items")
    
    if not items:
        print("⚠️  No items to alert")
        # 创建一个"无高价值线索"的消息
        alert_text = f"🎯 [{args.project}] Triage\n\n⚪ 无高价值线索\n\n扫描了 {stats.get('total_raw', 0)} 条 finding，\n过滤后剩余 {stats.get('after_noise_filter', 0)} 条，\n没有值得立即复查的。\n\n⏰ {datetime.now().strftime('%m-%d %H:%M')}"
        
        output_path = save_alert(alert_text, args.output)
        print(f"💾 Saved 'no alert' to: {output_path}")
        return 0
    
    print(f"📊 Items to format: {len(items)}")
    print(f"   🔴 needs_review: {len([i for i in items if i.get('confidence') == 'needs_review'])}")
    print(f"   🟡 candidate: {len([i for i in items if i.get('confidence') == 'candidate'])}")
    
    # 3. 格式化 - needs_review 单独一条，其他批量
    needs_review = [i for i in items if i.get("confidence") == "needs_review"]
    others = [i for i in items if i.get("confidence") != "needs_review"]
    
    output_files = []
    
    # needs_review 单独 alert（高优先级）
    for i, item in enumerate(needs_review[:3], 1):  # 最多3条
        alert = format_single_alert(item, args.project)
        output_path = args.output.replace(".txt", f"_needs_review_{i}.txt")
        save_alert(alert, output_path)
        output_files.append((output_path, "needs_review"))
        print(f"💾 Saved: {output_path}")
    
    # candidates 批量 alert
    if others:
        alert = format_batch_alert(others, args.project)
        output_path = args.output.replace(".txt", "_batch.txt")
        save_alert(alert, output_path)
        output_files.append((output_path, "batch"))
        print(f"💾 Saved: {output_path}")
    
    # 4. 如果是 test 模式，打印预览
    if args.test:
        print("\n" + "=" * 50)
        print("🧪 TEST MODE - Alert Preview")
        print("=" * 50)
        
        for path, alert_type in output_files[:2]:  # 预览前2个
            print(f"\n📄 {path} ({alert_type})")
            print("-" * 50)
            with open(path, "r") as f:
                content = f.read()
                # 截断显示
                if len(content) > 500:
                    print(content[:500] + "\n... (truncated)")
                else:
                    print(content)
        
        print("\n" + "=" * 50)
        print("✅ Test complete - Alerts saved locally")
        print("   To send: run send_telegram.py")
    else:
        print("\n✅ Alerts ready for sending")
        print(f"📌 Next step: Run send_telegram.py")
    
    return 0


if __name__ == "__main__":
    exit(main())
