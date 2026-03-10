#!/usr/bin/env python3
"""
next_target.py
从 target queue 中选取下一个最高优先级目标。

默认只选 status=ready，支持按协议类型、来源过滤。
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
    parser.add_argument("--include-status", "-x", nargs="+", 
                       default=["ready"],
                       help="Include targets with these statuses (default: ready)")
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


def filter_targets(targets, protocol_type=None, source=None, include_statuses=None):
    """按条件过滤目标"""
    filtered = targets
    
    # 按状态过滤（默认只选 ready）
    if include_statuses:
        include_statuses = [s.lower() for s in include_statuses]
        filtered = [t for t in filtered if t.get("status", "ready").lower() in include_statuses]
    
    # 按协议类型过滤
    if protocol_type:
        protocol_type = protocol_type.lower()
        filtered = [t for t in filtered if t.get("protocol_type", "").lower() == protocol_type]
    
    # 按来源过滤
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
    print(f"   🆔 Target ID: {target.get('target_id', 'N/A')}")
    print(f"   Project: {target.get('project', target.get('source_name', 'N/A'))}")
    print(f"   Priority: {target.get('priority', 'unknown').upper()}")
    print(f"   Protocol Type: {target.get('protocol_type', 'unknown')}")
    print(f"   Source: {target.get('source_name', 'unknown')}")
    print(f"   Type: {target.get('type', 'unknown')}")
    print(f"   Status: {target.get('status', 'ready')}")
    print()
    print(f"   Repo URL: {target.get('repo_url') or target.get('source_url', 'N/A')}")
    print()
    
    if target.get('notes'):
        print(f"   Notes: {target.get('notes')}")
    
    print("=" * 60)
    
    # 输出 target_id（便于脚本串联）
    print(f"\n📋 Target ID for scripts: {target.get('target_id')}")


def display_summary(targets, filtered_count, protocol_type=None, source=None, include_statuses=None):
    """显示过滤摘要"""
    print("\n📊 Filter Summary")
    print("-" * 60)
    print(f"   Total in queue: {len(targets)}")
    
    filters = []
    if include_statuses:
        filters.append(f"status in [{', '.join(include_statuses)}]")
    if protocol_type:
        filters.append(f"protocol_type={protocol_type}")
    if source:
        filters.append(f"source={source}")
    
    if filters:
        print(f"   Filters: {'; '.join(filters)}")
        print(f"   After filter: {filtered_count}")
    else:
        print("   No filters applied")
    
    if filtered_count == 0:
        print("\n   ⚠️  No targets match the criteria")
        
        # 显示可用的选项
        all_statuses = set(t.get("status", "ready") for t in targets)
        protocol_types = set(t.get("protocol_type", "unknown") for t in targets)
        sources = set(t.get("source_name", "unknown") for t in targets)
        
        print(f"\n   Available statuses: {', '.join(sorted(all_statuses))}")
        print(f"   Available protocol types: {', '.join(sorted(protocol_types))}")
        print(f"   Available sources: {', '.join(sorted(sources))}")
        print("\n   To include other statuses, use --include-status:")
        print("      --include-status ready cloned scanned")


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
    
    # 3. 过滤（默认只选 ready）
    filtered = filter_targets(targets, args.protocol_type, args.source, args.include_status)
    
    # 显示过滤摘要
    display_summary(targets, len(filtered), args.protocol_type, args.source, args.include_status)
    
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
    
    target_id = selected.get('target_id')
    
    if selected.get("status") == "ready":
        print(f"\n   # Run full pipeline:")
        print(f"   python3 scripts/run_target_pipeline.py --target-id {target_id}")
        print()
        print(f"   # Or dry run first:")
        print(f"   python3 scripts/run_target_pipeline.py --target-id {target_id} --dry-run")
    elif selected.get("status") in ["cloned", "scanned", "triaged"]:
        print(f"\n   # Continue pipeline from current status:")
        print(f"   python3 scripts/run_target_pipeline.py --target-id {target_id}")
    elif selected.get("status") == "reviewed":
        print(f"\n   # Target already reviewed. Mark as skipped or reset:")
        print(f"   python3 scripts/update_target_status.py --target-id {target_id} --status skipped")
    elif selected.get("status") == "skipped":
        print(f"\n   # Target was skipped. Reset to ready to reprocess:")
        print(f"   python3 scripts/update_target_status.py --target-id {target_id} --status ready")
    elif selected.get("status", "").startswith("failed_"):
        print(f"\n   # Target failed previously. Retry:")
        print(f"   python3 scripts/run_target_pipeline.py --target-id {target_id}")
        print(f"\n   # Or mark as skipped:")
        print(f"   python3 scripts/update_target_status.py --target-id {target_id} --status skipped")
    
    return 0


if __name__ == "__main__":
    exit(main())
