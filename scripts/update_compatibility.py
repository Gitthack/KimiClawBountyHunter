#!/usr/bin/env python3
"""
update_compatibility.py
更新项目扫描兼容性注册表

用法：
  python3 scripts/update_compatibility.py --project synthetix --status direct
  python3 scripts/update_compatibility.py --project yearn-vaults --status unsupported --blocker vyper
"""

import argparse
import json
import os
from datetime import datetime


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Update project scanning compatibility")
    parser.add_argument("--project", "-p", required=True, help="Project name")
    parser.add_argument("--status", "-s", choices=["direct", "needs_env", "unsupported", "unknown"],
                        help="Compatibility status")
    parser.add_argument("--blocker", "-b", help="Blocker type (vyper, node_version, hardhat_compile, missing_artifacts, unsupported_language)")
    parser.add_argument("--detail", "-d", help="Blocker detail description")
    parser.add_argument("--workaround", "-w", help="Suggested workaround")
    parser.add_argument("--scanner", "-c", choices=["slither", "manual", "skip"],
                        help="Preferred scanner")
    parser.add_argument("--notes", "-n", help="Additional notes")
    parser.add_argument("--config", default="configs/compatibility_registry.json",
                        help="Compatibility registry path")
    return parser.parse_args()


def load_registry(config_path):
    """加载兼容性注册表"""
    if not os.path.exists(config_path):
        print(f"⚠️  Registry not found: {config_path}")
        return None
    
    try:
        with open(config_path, "r") as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Error loading registry: {e}")
        return None


def save_registry(registry, config_path):
    """保存兼容性注册表"""
    try:
        with open(config_path, "w") as f:
            json.dump(registry, f, indent=2)
        return True
    except Exception as e:
        print(f"❌ Error saving registry: {e}")
        return False


def find_project_entry(registry, project_name):
    """查找项目条目"""
    entries = registry.get("compatibility_registry", [])
    for entry in entries:
        if entry.get("project") == project_name:
            return entry
    return None


def create_new_entry(project_name):
    """创建新的项目条目"""
    return {
        "project": project_name,
        "repo_url": None,
        "language": "solidity",
        "framework": "unknown",
        "scan_status": "unknown",
        "compatibility": "unknown",
        "preferred_scanner": "slither",
        "blocker_type": None,
        "blocker_detail": None,
        "suggested_workaround": None,
        "notes": None,
        "last_checked_at": None,
        "updated_at": None
    }


def update_entry(entry, args):
    """更新项目条目"""
    now = datetime.now().isoformat() + "Z"
    
    # 更新兼容性状态
    if args.status:
        entry["compatibility"] = args.status
        entry["scan_status"] = "compatible" if args.status == "direct" else "blocked" if args.status == "unsupported" else "unknown"
        entry["last_checked_at"] = now
    
    # 更新 scanner
    if args.scanner:
        entry["preferred_scanner"] = args.scanner
    
    # 更新 blocker 信息
    if args.blocker:
        entry["blocker_type"] = args.blocker
    
    if args.detail:
        entry["blocker_detail"] = args.detail
    
    if args.workaround:
        entry["suggested_workaround"] = args.workaround
    
    if args.notes:
        entry["notes"] = args.notes
    
    entry["updated_at"] = now
    
    return entry


def print_entry(entry):
    """打印项目条目"""
    print("\n" + "=" * 60)
    print(f"📋 Project: {entry['project']}")
    print("=" * 60)
    print(f"   Language: {entry.get('language', 'unknown')}")
    print(f"   Framework: {entry.get('framework', 'unknown')}")
    print(f"   Compatibility: {entry.get('compatibility', 'unknown')}")
    print(f"   Scan Status: {entry.get('scan_status', 'unknown')}")
    print(f"   Preferred Scanner: {entry.get('preferred_scanner', 'unknown')}")
    
    if entry.get('blocker_type'):
        print(f"\n   ⚠️  Blocker Type: {entry['blocker_type']}")
        if entry.get('blocker_detail'):
            print(f"   Detail: {entry['blocker_detail']}")
        if entry.get('suggested_workaround'):
            print(f"   Workaround: {entry['suggested_workaround']}")
    
    if entry.get('notes'):
        print(f"\n   📝 Notes: {entry['notes']}")
    
    print(f"\n   Last Checked: {entry.get('last_checked_at', 'N/A')}")
    print(f"   Updated: {entry.get('updated_at', 'N/A')}")


def main():
    """主函数"""
    args = parse_args()
    
    print("🔄 Update Compatibility Registry")
    print("=" * 60)
    
    # 加载注册表
    registry = load_registry(args.config)
    if registry is None:
        return 1
    
    # 查找或创建项目条目
    entry = find_project_entry(registry, args.project)
    if entry:
        print(f"\n📝 Updating existing entry: {args.project}")
    else:
        print(f"\n➕ Creating new entry: {args.project}")
        entry = create_new_entry(args.project)
        registry["compatibility_registry"].append(entry)
    
    # 更新条目
    entry = update_entry(entry, args)
    
    # 保存注册表
    if save_registry(registry, args.config):
        print(f"\n✅ Registry updated: {args.config}")
        print_entry(entry)
        return 0
    else:
        return 1


if __name__ == "__main__":
    exit(main())
