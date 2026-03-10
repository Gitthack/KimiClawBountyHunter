#!/usr/bin/env python3
"""
next_target.py
从 target queue 中选取下一个最高优先级目标。

支持按协议类型、来源过滤。
"""

import argparse
import json
import os
from pathlib import Path
from datetime import datetime


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Get next target from queue")
    parser.add_argument("--queue", "-q", help="Queue file path (auto-detect if not set)")
    parser.add_argument("--protocol-type", "-p", help="Filter by protocol type (e.g., lending, dex, bridge)")
    parser.add_argument("--source", "-s", help="Filter by source (e.g., manual, immunefi, code4rena)")
    parser.add_argument("--index", "-i", type=int, default=0, help="Target index (0 = first, 1 = second, default: 0)")
    return parser.parse_args()


def find_latest_queue(queue_dir="data/incoming"):
    """查找最新的 target queue 文件"""
    if not os.path.exists(queue_dir):
        return None
    
    files = [f for f in os.listdir(queue_dir) 
             if f.startswith("targets_queue_") and f.endswith(".json")]
    
    if not files:
        return None
    
    # 按文件名排序（包含日期）
    files.sort(reverse=True)
    return os.path.join(queue_dir, files[0])


def load_queue(queue_path):
    """加载 target queue"""
    try:
        with open(queue_path, "r") as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Error loading queue: {e}")
        return None


def filter_targets(targets, protocol_type=None, source=None):
    """按条件过滤目标"""
    filtered = targets
    
    if protocol_type:
        protocol_type = protocol_type.lower()
        filtered = [t for t in filtered if t.get("protocol_type", "").lower() == protocol_type]
    
    if source:
        source = source.lower()
        filtered = [t for t in filtered if t.get("source_name", "").lower() == source]
    
    return filtered


def display_target(target, index=0):
    """显示目标信息"""
    print("\n" + "=" * 60)
    print("🎯 Next Target")
    print("=" * 60)
    print(f"   Queue Index: #{index}")
    print(f"   Target ID: {target.get('target_id', 'N/A')}")
    print(f"   Project: {target.get('project', target.get('source_name', 'N/A'))}")
    print(f"   Priority: {target.get('priority', 'unknown').upper()}")
    print(f"   Protocol Type: {target.get('protocol_type', 'unknown')}")
    print(f"   Source: {target.get('source_name', 'unknown')}")
    print(f"   Type: {target.get('type', 'unknown')}")
    print()
    print(f"   Repo URL: {target.get('repo_url') or target.get('source_url', 'N/A')}")
    print()
    print(f"   Status: {target.get('status', 'unknown')}")
    if target.get('notes'):
        print(f"   Notes: {target.get('notes')}")
    print("=" * 60)


def display_summary(targets, filtered_count, protocol_type=None, source=None):
    """显示过滤摘要"""
    print("\n📊 Filter Summary")
    print("-" * 60)
    print(f"   Total in queue: {len(targets)}")
    
    if protocol_type or source:
        filters = []
        if protocol_type:
            filters.append(f"protocol_type={protocol_type}")
        if source:
            filters.append(f"source={source}")
        print(f"   Filters: {', '.join(filters)}")
        print(f"   After filter: {filtered_count}")
    else:
        print("   No filters applied")
    
    if filtered_count == 0:
        print("\n   ⚠️  No targets match the criteria")
        
        # 显示可用的选项
        protocol_types = set(t.get("protocol_type", "unknown") for t in targets)
        sources = set(t.get("source_name", "unknown") for t in targets)
        
        print(f"\n   Available protocol types: {', '.join(sorted(protocol_types))}")
        print(f"   Available sources: {', '.join(sorted(sources))}")


def main():
    """主函数"""
    args = parse_args()
    
    print("📋 Next Target Selector")
    print("=" * 60)
    
    # 1. 查找 queue 文件
    queue_path = args.queue or find_latest_queue()
    if not queue_path or not os.path.exists(queue_path):
        print("❌ Target queue not found")
        print("   Run: python3 scripts/fetch_targets.py")
        return 1
    
    print(f"📄 Queue file: {queue_path}")
    
    # 2. 加载 queue
    queue_data = load_queue(queue_path)
    if not queue_data:
        return 1
    
    targets = queue_data.get("targets", [])
    if not targets:
        print("⚠️  Queue is empty")
        return 0
    
    print(f"📊 Total targets: {len(targets)}")
    
    # 3. 过滤
    filtered = filter_targets(targets, args.protocol_type, args.source)
    
    # 显示过滤摘要
    display_summary(targets, len(filtered), args.protocol_type, args.source)
    
    # 4. 选择目标
    if not filtered:
        return 1
    
    if args.index >= len(filtered):
        print(f"\n❌ Index out of range: {args.index} (max: {len(filtered) - 1})")
        return 1
    
    selected = filtered[args.index]
    original_index = targets.index(selected)
    
    # 5. 显示目标
    display_target(selected, original_index)
    
    # 6. 输出下一步命令
    print("\n📌 Suggested next steps:")
    
    if selected.get("repo_url"):
        repo_url = selected["repo_url"]
        project_name = selected.get("project", "unknown")
        repo_dir = f"data/repos/{project_name}"
        
        print(f"\n   # Clone the repo:")
        print(f"   python3 scripts/clone_repo.py --url {repo_url} --dir {repo_dir} --execute")
        print()
        print(f"   # Run Slither scan:")
        print(f"   python3 scripts/run_scan.py --project {project_name} --repo-dir {repo_dir}")
        print()
        print(f"   # Full pipeline:")
        print(f"   python3 scripts/ingest_scan.py --input data/incoming/{project_name}_slither.json --project {project_name} && \\")
        print(f"   python3 scripts/triage_findings.py --project {project_name} && \\")
        print(f"   python3 scripts/format_alert.py --project {project_name} && \\")
        print(f"   python3 scripts/send_telegram.py")
    else:
        print("   This target requires manual investigation (no direct repo URL)")
    
    return 0


if __name__ == "__main__":
    exit(main())
