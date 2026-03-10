#!/usr/bin/env python3
"""
update_case.py
更新 case 状态，支持人工复查后的状态流转。

支持状态：false_positive, needs_review, monitoring, closed
"""

import argparse
import json
import os
from datetime import datetime
from pathlib import Path


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Update case status")
    parser.add_argument("--project", "-p", required=True, help="Project name")
    parser.add_argument("--case-id", "-c", required=True, help="Case ID to update")
    parser.add_argument("--status", "-s", required=True, 
                       choices=["false_positive", "needs_review", "monitoring", "closed"],
                       help="New status")
    parser.add_argument("--notes", "-n", help="Additional notes")
    parser.add_argument("--cases-dir", "-d", default="data/cases", help="Cases directory")
    return parser.parse_args()


def find_case_file(project, cases_dir="data/cases"):
    """查找项目的 case 文件"""
    pattern = f"{project}_cases_"
    
    if not os.path.exists(cases_dir):
        return None
    
    files = [f for f in os.listdir(cases_dir) 
             if f.startswith(pattern) and f.endswith(".json") and f != "noise_registry.json"]
    
    if not files:
        return None
    
    # 返回最新的
    files.sort(reverse=True)
    return os.path.join(cases_dir, files[0])


def load_cases(case_path):
    """加载 case 文件"""
    if not case_path or not os.path.exists(case_path):
        return None
    
    with open(case_path, "r") as f:
        return json.load(f)


def save_cases(cases_data, case_path):
    """保存 case 文件"""
    with open(case_path, "w") as f:
        json.dump(cases_data, f, indent=2)


def update_noise_registry(case, noise_path="data/cases/noise_registry.json"):
    """更新噪音登记簿"""
    Path(os.path.dirname(noise_path)).mkdir(parents=True, exist_ok=True)
    
    # 加载现有登记簿
    registry = {"entries": [], "updated_at": datetime.now().isoformat()}
    if os.path.exists(noise_path):
        with open(noise_path, "r") as f:
            registry = json.load(f)
    
    # 检查是否已存在相同条目
    existing_key = f"{case.get('project')}:{case.get('file')}:{case.get('title')}"
    
    for entry in registry.get("entries", []):
        entry_key = f"{entry.get('project')}:{entry.get('file')}:{entry.get('title')}"
        if entry_key == existing_key:
            # 更新现有条目
            entry["status"] = "false_positive"
            entry["notes"] = case.get("notes", "")
            entry["updated_at"] = datetime.now().isoformat()
            entry["count"] = entry.get("count", 1) + 1
            break
    else:
        # 添加新条目
        registry["entries"].append({
            "project": case.get("project"),
            "title": case.get("title"),
            "file": case.get("file"),
            "check": case.get("check"),
            "location": case.get("location"),
            "notes": case.get("notes", ""),
            "first_marked_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "count": 1
        })
    
    registry["updated_at"] = datetime.now().isoformat()
    
    with open(noise_path, "w") as f:
        json.dump(registry, f, indent=2)
    
    return noise_path


def main():
    """主函数"""
    args = parse_args()
    
    print("📝 Update Case")
    print("=" * 60)
    print(f"📁 Project: {args.project}")
    print(f"🆔 Case ID: {args.case_id}")
    print(f"📊 New Status: {args.status}")
    if args.notes:
        print(f"📝 Notes: {args.notes}")
    print("-" * 60)
    
    # 1. 查找 case 文件
    case_path = find_case_file(args.project, args.cases_dir)
    if not case_path:
        print(f"❌ Case file not found for project: {args.project}")
        print(f"   Run triage first: triage_findings.py --project {args.project}")
        return 1
    
    print(f"📄 Case file: {case_path}")
    
    # 2. 加载 cases
    cases_data = load_cases(case_path)
    if not cases_data:
        print("❌ Failed to load cases")
        return 1
    
    # 3. 查找并更新 case
    cases = cases_data.get("cases", [])
    found = False
    
    for case in cases:
        if case.get("case_id") == args.case_id:
            # 记录状态变更历史
            old_status = case.get("status", "unknown")
            
            # 更新 case
            case["status"] = args.status
            case["updated_at"] = datetime.now().isoformat()
            
            # 追加 notes
            if args.notes:
                existing_notes = case.get("notes", "")
                if existing_notes:
                    case["notes"] = f"{existing_notes}\n[{datetime.now().strftime('%Y-%m-%d %H:%M')}] {args.notes}"
                else:
                    case["notes"] = f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] {args.notes}"
            
            # 记录状态变更
            if "status_history" not in case:
                case["status_history"] = []
            case["status_history"].append({
                "from": old_status,
                "to": args.status,
                "at": datetime.now().isoformat()
            })
            
            found = True
            updated_case = case
            break
    
    if not found:
        print(f"❌ Case ID not found: {args.case_id}")
        print(f"   Available cases in {args.project}:")
        for case in cases[:10]:  # 显示前10个
            print(f"      - {case.get('case_id')}: {case.get('title', 'Untitled')[:50]}")
        return 1
    
    # 4. 如果是 false_positive，更新噪音登记簿
    if args.status == "false_positive":
        noise_path = update_noise_registry(updated_case)
        print(f"📚 Added to noise registry: {noise_path}")
    
    # 5. 保存
    save_cases(cases_data, case_path)
    
    print("-" * 60)
    print("✅ Case updated successfully")
    print(f"   Case ID: {args.case_id}")
    print(f"   Status: {args.status}")
    print(f"   Updated: {datetime.now().isoformat()}")
    
    if args.status == "false_positive":
        print(f"\n💡 This pattern is now recorded as noise.")
        print(f"   Future triage will deprioritize similar findings.")
    
    print(f"\n📌 Next: Run triage_findings.py again to see deprioritization effect")
    
    return 0


if __name__ == "__main__":
    exit(main())
