#!/usr/bin/env python3
"""
update_target_status.py
更新 target 在 queue 中的状态。

支持状态：ready, cloned, scanned, triaged, reviewed, skipped
"""

import argparse
import json
import os
from datetime import datetime
from pathlib import Path


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Update target status in queue")
    parser.add_argument("--target-id", "-t", required=True, help="Target ID to update")
    parser.add_argument("--status", "-s", required=True,
                       choices=["ready", "cloned", "scanned", "triaged", "reviewed", "skipped"],
                       help="New status")
    parser.add_argument("--notes", "-n", help="Additional notes")
    parser.add_argument("--queue", "-q", help="Queue file path (auto-detect if not set)")
    return parser.parse_args()


def find_latest_queue(queue_dir="data/incoming"):
    """查找最新的 target queue 文件"""
    if not os.path.exists(queue_dir):
        return None
    
    files = [f for f in os.listdir(queue_dir) 
             if f.startswith("targets_queue_") and f.endswith(".json")]
    
    if not files:
        return None
    
    files.sort(reverse=True)
    return os.path.join(queue_dir, files[0])


def load_queue(queue_path):
    """加载 queue"""
    if not queue_path or not os.path.exists(queue_path):
        return None
    
    with open(queue_path, "r") as f:
        return json.load(f)


def save_queue(queue_data, queue_path):
    """保存 queue"""
    with open(queue_path, "w") as f:
        json.dump(queue_data, f, indent=2)


def update_target_status(queue_data, target_id, new_status, notes=None):
    """更新 target 状态"""
    targets = queue_data.get("targets", [])
    
    for target in targets:
        if target.get("target_id") == target_id:
            old_status = target.get("status", "unknown")
            
            # 更新状态
            target["status"] = new_status
            target["updated_at"] = datetime.now().isoformat()
            
            # 追加 notes
            if notes:
                existing_notes = target.get("status_notes", "")
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
                new_note = f"[{timestamp}] {new_status}: {notes}"
                
                if existing_notes:
                    target["status_notes"] = f"{existing_notes}\n{new_note}"
                else:
                    target["status_notes"] = new_note
            
            # 记录状态历史
            if "status_history" not in target:
                target["status_history"] = []
            
            target["status_history"].append({
                "from": old_status,
                "to": new_status,
                "at": datetime.now().isoformat()
            })
            
            return True, target, old_status
    
    return False, None, None


def main():
    """主函数"""
    args = parse_args()
    
    print("📝 Update Target Status")
    print("=" * 60)
    print(f"🆔 Target ID: {args.target_id}")
    print(f"📊 New Status: {args.status}")
    if args.notes:
        print(f"📝 Notes: {args.notes}")
    print("-" * 60)
    
    # 1. 查找 queue 文件
    queue_path = args.queue or find_latest_queue()
    if not queue_path:
        print("❌ No target queue found")
        print("   Run: python3 scripts/fetch_targets.py")
        return 1
    
    print(f"📄 Queue: {queue_path}")
    
    # 2. 加载 queue
    queue_data = load_queue(queue_path)
    if not queue_data:
        print("❌ Failed to load queue")
        return 1
    
    # 3. 更新状态
    success, target, old_status = update_target_status(
        queue_data, args.target_id, args.status, args.notes
    )
    
    if not success:
        print(f"❌ Target not found: {args.target_id}")
        print("\n   Available targets:")
        for t in queue_data.get("targets", [])[:10]:
            print(f"      - {t.get('target_id')}: {t.get('project', 'N/A')}")
        return 1
    
    # 4. 保存
    save_queue(queue_data, queue_path)
    
    print("-" * 60)
    print("✅ Status updated")
    print(f"   Target: {target.get('project', args.target_id)}")
    print(f"   From: {old_status}")
    print(f"   To: {args.status}")
    print(f"   Updated: {datetime.now().isoformat()}")
    
    if args.status == "skipped":
        print("\n💡 Target marked as skipped.")
        print("   It won't appear in next_target.py default selection.")
    
    return 0


if __name__ == "__main__":
    exit(main())
