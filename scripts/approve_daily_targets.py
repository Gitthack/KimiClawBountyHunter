#!/usr/bin/env python3
"""
approve_daily_targets.py
人工审核每日目标

读取 daily_targets，输出建议，等待人工批准
生成 approved_daily_targets.json

用法：
  python3 scripts/approve_daily_targets.py
  python3 scripts/approve_daily_targets.py --auto-approve
  python3 scripts/approve_daily_targets.py --reject-project yearn-starter-pack
"""

import argparse
import json
import os
from datetime import datetime
from pathlib import Path


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Approve daily bounty targets")
    parser.add_argument("--input", "-i", help="Input daily targets JSON")
    parser.add_argument("--verified", "-v", help="Input verified targets JSON")
    parser.add_argument("--output-dir", "-o", default="data/incoming", help="Output directory")
    parser.add_argument("--auto-approve", "-a", action="store_true", help="Auto approve (use with caution)")
    parser.add_argument("--reject-project", "-r", action="append", help="Reject specific project")
    parser.add_argument("--approve-project", "-p", action="append", help="Approve specific project")
    return parser.parse_args()


def load_json(filepath):
    """加载 JSON"""
    try:
        with open(filepath, "r") as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Error loading {filepath}: {e}")
        return None


def find_latest_file(pattern, input_dir="data/incoming"):
    """查找最新文件"""
    if not os.path.exists(input_dir):
        return None
    files = [f for f in os.listdir(input_dir) if f.startswith(pattern) and f.endswith(".json")]
    if not files:
        return None
    files.sort(reverse=True)
    return os.path.join(input_dir, files[0])


def print_candidate(i, target, verified_info=None):
    """打印候选信息"""
    print(f"\n{'='*70}")
    print(f"📋 Candidate {i}: {target['project']}")
    print("=" * 70)
    print(f"   Repo: {target['repo_url']}")
    print(f"   Protocol: {target.get('protocol_type', 'unknown')}")
    print(f"   Score: {target.get('score', 'N/A')}")
    print(f"   Reason: {target.get('reason', 'N/A')}")
    
    if verified_info:
        status_emoji = {
            "verified": "✅",
            "likely": "🟢",
            "weak": "🟡",
            "reject": "❌"
        }.get(verified_info.get("scope_status"), "❓")
        
        print(f"\n   {status_emoji} Scope Status: {verified_info.get('scope_status', 'unknown')}")
        print(f"   Official Score: {verified_info.get('official_score', 0)}")
        print(f"   Relevance Score: {verified_info.get('relevance_score', 0)}")
        print(f"   Is Fork: {verified_info.get('is_fork', False)}")
        print(f"   Recommended Action: {verified_info.get('recommended_action', 'unknown')}")
        
        if verified_info.get("official_reasons"):
            print(f"\n   Official Signals:")
            for r in verified_info["official_reasons"][:3]:
                print(f"      • {r}")
        
        if verified_info.get("relevance_reasons"):
            print(f"\n   Relevance Signals:")
            for r in verified_info["relevance_reasons"][:3]:
                print(f"      • {r}")


def get_user_decision(project_name, recommended_action):
    """获取用户决定"""
    while True:
        prompt = f"\n🤔 Approve {project_name}? (recommended: {recommended_action})\n"
        prompt += "   [y] approve / [n] reject / [s] skip / [q] quit: "
        
        choice = input(prompt).strip().lower()
        
        if choice in ["y", "yes"]:
            return "approve"
        elif choice in ["n", "no", "reject"]:
            return "reject"
        elif choice in ["s", "skip"]:
            return "skip"
        elif choice in ["q", "quit"]:
            return "quit"
        else:
            print("   Invalid choice, try again")


def main():
    """主函数"""
    args = parse_args()
    
    print("=" * 70)
    print("✅ Daily Target Approval Gate")
    print("=" * 70)
    
    if args.auto_approve:
        print("⚠️  AUTO-APPROVE MODE ENABLED")
        print("   Targets will be approved without manual review!")
        print()
    
    # 加载 daily targets
    if args.input:
        daily_file = args.input
    else:
        daily_file = find_latest_file("daily_targets_")
    
    if not daily_file or not os.path.exists(daily_file):
        print("❌ No daily targets file found")
        print("   Run: python3 scripts/select_daily_targets.py")
        return 1
    
    print(f"📂 Loading daily targets: {daily_file}")
    daily_data = load_json(daily_file)
    if not daily_data:
        return 1
    
    targets = daily_data.get("targets", [])
    print(f"   Targets: {len(targets)}")
    
    # 加载 verified targets（如果有）
    verified_map = {}
    if args.verified:
        verified_file = args.verified
    else:
        verified_file = find_latest_file("verified_targets_")
    
    if verified_file and os.path.exists(verified_file):
        print(f"📂 Loading verified data: {verified_file}")
        verified_data = load_json(verified_file)
        if verified_data:
            for v in verified_data.get("verified_targets", []):
                verified_map[v["project"]] = v
    
    if not targets:
        print("⚠️  No targets to approve")
        return 0
    
    # 处理每个目标
    approved = []
    rejected = []
    skipped = []
    
    for i, target in enumerate(targets, 1):
        project = target["project"]
        verified_info = verified_map.get(project)
        
        # 检查命令行参数
        if args.reject_project and project in args.reject_project:
            print(f"\n❌ Rejecting {project} (command line)")
            rejected.append({**target, "reject_reason": "command line"})
            continue
        
        if args.approve_project and project in args.approve_project:
            print(f"\n✅ Approving {project} (command line)")
            approved.append(target)
            continue
        
        # 打印信息
        print_candidate(i, target, verified_info)
        
        # 自动批准或询问
        if args.auto_approve:
            if verified_info and verified_info.get("scope_status") == "reject":
                print(f"\n❌ Auto-rejecting {project} (scope_status: reject)")
                rejected.append({**target, "reject_reason": "auto-rejected by scope"})
            elif verified_info and verified_info.get("recommended_action") == "skip":
                print(f"\n⏭️  Auto-skipping {project} (recommended: skip)")
                skipped.append(target)
            else:
                print(f"\n✅ Auto-approving {project}")
                approved.append(target)
        else:
            # 人工确认
            recommended = verified_info.get("recommended_action", "manual_review") if verified_info else "manual_review"
            decision = get_user_decision(project, recommended)
            
            if decision == "approve":
                approved.append(target)
            elif decision == "reject":
                reject_reason = input(f"   Reject reason: ").strip() or "manual reject"
                rejected.append({**target, "reject_reason": reject_reason})
            elif decision == "skip":
                skipped.append(target)
            elif decision == "quit":
                print("\n👋 Saving partial results...")
                break
    
    # 保存结果
    Path(args.output_dir).mkdir(parents=True, exist_ok=True)
    date_str = datetime.now().strftime("%Y%m%d")
    
    approved_file = os.path.join(args.output_dir, f"approved_daily_targets_{date_str}.json")
    approved_data = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "generated_at": datetime.now().isoformat(),
        "auto_approve": args.auto_approve,
        "total_candidates": len(targets),
        "approved_count": len(approved),
        "rejected_count": len(rejected),
        "skipped_count": len(skipped),
        "approved_targets": approved,
        "rejected_targets": rejected,
        "skipped_targets": skipped
    }
    
    with open(approved_file, "w") as f:
        json.dump(approved_data, f, indent=2)
    
    # 打印摘要
    print("\n" + "=" * 70)
    print("📊 Approval Summary")
    print("=" * 70)
    print(f"\nTotal candidates: {len(targets)}")
    print(f"✅ Approved: {len(approved)}")
    print(f"❌ Rejected: {len(rejected)}")
    print(f"⏭️  Skipped: {len(skipped)}")
    
    if approved:
        print(f"\n✅ Approved Targets:")
        for t in approved:
            print(f"   • {t['project']} ({t.get('protocol_type', 'unknown')}, score: {t.get('score', 'N/A')})")
    
    print(f"\n💾 Saved to: {approved_file}")
    
    if approved:
        print(f"\n🚀 Ready to scan!")
        print(f"   Run: python3 scripts/run_daily_pipeline.py")
    else:
        print(f"\n⚠️  No targets approved for today")
    
    print("=" * 70)
    return 0


if __name__ == "__main__":
    exit(main())
