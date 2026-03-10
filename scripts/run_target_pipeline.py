#!/usr/bin/env python3
"""
run_target_pipeline.py
执行单个 target 的完整 pipeline。

流程：clone → scan → ingest → triage → format_alert
可选：send_telegram（需显式 --send-telegram）

每步成功后更新 target 状态，失败则中断并报告。
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Run full pipeline for a target")
    parser.add_argument("--target-id", "-t", help="Target ID (auto-select if not set)")
    parser.add_argument("--dry-run", "-d", action="store_true", help="Dry run (don't execute)")
    parser.add_argument("--send-telegram", action="store_true", help="Send Telegram alert after pipeline")
    parser.add_argument("--skip-if-failed", action="store_true", help="Skip steps that already failed before")
    return parser.parse_args()


def find_latest_queue(queue_dir="data/incoming"):
    """查找最新的 target queue"""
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
    try:
        with open(queue_path, "r") as f:
            return json.load(f)
    except:
        return None


def find_target(queue_data, target_id):
    """在 queue 中查找 target"""
    for target in queue_data.get("targets", []):
        if target.get("target_id") == target_id:
            return target
    return None


def find_next_ready_target(queue_data):
    """查找下一个 ready 的 target"""
    for target in queue_data.get("targets", []):
        status = target.get("status", "ready")
        if status == "ready":
            return target
    return None


def update_target_status(queue_path, target_id, new_status, notes=None):
    """更新 target 状态"""
    try:
        with open(queue_path, "r") as f:
            queue_data = json.load(f)
        
        for target in queue_data.get("targets", []):
            if target.get("target_id") == target_id:
                target["status"] = new_status
                target["updated_at"] = datetime.now().isoformat()
                
                if notes:
                    if "pipeline_notes" not in target:
                        target["pipeline_notes"] = []
                    target["pipeline_notes"].append({
                        "status": new_status,
                        "note": notes,
                        "at": datetime.now().isoformat()
                    })
                
                break
        
        with open(queue_path, "w") as f:
            json.dump(queue_data, f, indent=2)
        
        return True
    except Exception as e:
        print(f"   ⚠️  Failed to update status: {e}")
        return False


def run_step(step_name, cmd, dry_run=False):
    """执行单个步骤"""
    print(f"\n🔧 Step: {step_name}")
    print("-" * 60)
    
    if dry_run:
        print(f"   [DRY RUN] Would execute:")
        print(f"   {' '.join(cmd)}")
        return True, "dry_run"
    
    try:
        print(f"   Executing: {' '.join(cmd)}")
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=600  # 10分钟超时
        )
        
        if result.returncode == 0:
            print(f"   ✅ {step_name} completed")
            return True, None
        else:
            error = result.stderr[-500:] if result.stderr else "Unknown error"
            print(f"   ❌ {step_name} failed")
            print(f"   Error: {error}")
            return False, error
            
    except subprocess.TimeoutExpired:
        return False, "Timeout (10 minutes)"
    except Exception as e:
        return False, str(e)


def run_pipeline(target, queue_path, dry_run=False, send_telegram=False):
    """执行完整 pipeline"""
    target_id = target.get("target_id")
    project = target.get("project") or target.get("source_name", "unknown")
    repo_url = target.get("repo_url")
    
    print("\n" + "=" * 60)
    print(f"🚀 Running Pipeline for: {project}")
    print("=" * 60)
    print(f"   Target ID: {target_id}")
    print(f"   Repo: {repo_url}")
    print(f"   Dry Run: {dry_run}")
    print(f"   Send Telegram: {send_telegram}")
    
    if not repo_url:
        print("\n❌ No repo_url in target")
        return False, "missing_repo_url"
    
    repo_dir = f"data/repos/{project}"
    
    # Step 1: Clone
    if target.get("status") in ["ready", None]:
        print("\n📦 Step 1/5: Clone Repository")
        success, error = run_step(
            "Clone",
            ["python3", "scripts/clone_repo.py", "--url", repo_url, "--dir", repo_dir, "--execute"],
            dry_run
        )
        
        if not success and not dry_run:
            update_target_status(queue_path, target_id, "failed_clone", error)
            return False, "clone_failed"
        
        if not dry_run:
            update_target_status(queue_path, target_id, "cloned")
    else:
        print("\n📦 Step 1/5: Clone Repository [SKIPPED - already done]")
    
    # Step 2: Scan
    if target.get("status") in ["ready", "cloned"] or dry_run:
        print("\n🔍 Step 2/5: Run Slither Scan")
        success, error = run_step(
            "Scan",
            ["python3", "scripts/run_scan.py", "--project", project, "--repo-dir", repo_dir],
            dry_run
        )
        
        if not success and not dry_run:
            update_target_status(queue_path, target_id, "failed_scan", error)
            return False, "scan_failed"
        
        if not dry_run:
            update_target_status(queue_path, target_id, "scanned")
    else:
        print("\n🔍 Step 2/5: Run Slither Scan [SKIPPED - already done]")
    
    # Step 3: Ingest
    scan_file = f"data/incoming/{project}_slither.json"
    if target.get("status") in ["ready", "cloned", "scanned"] or dry_run:
        print("\n📥 Step 3/5: Ingest Scan Results")
        success, error = run_step(
            "Ingest",
            ["python3", "scripts/ingest_scan.py", "--input", scan_file, "--project", project],
            dry_run
        )
        
        if not success and not dry_run:
            update_target_status(queue_path, target_id, "failed_ingest", error)
            return False, "ingest_failed"
        
        if not dry_run:
            update_target_status(queue_path, target_id, "ingested")
    else:
        print("\n📥 Step 3/5: Ingest Scan Results [SKIPPED - already done]")
    
    # Step 4: Triage
    if target.get("status") in ["ready", "cloned", "scanned", "ingested"] or dry_run:
        print("\n🔎 Step 4/5: Triage Findings")
        success, error = run_step(
            "Triage",
            ["python3", "scripts/triage_findings.py", "--project", project],
            dry_run
        )
        
        if not success and not dry_run:
            update_target_status(queue_path, target_id, "failed_triage", error)
            return False, "triage_failed"
        
        if not dry_run:
            update_target_status(queue_path, target_id, "triaged")
    else:
        print("\n🔎 Step 4/5: Triage Findings [SKIPPED - already done]")
    
    # Step 5: Format Alert
    if target.get("status") in ["ready", "cloned", "scanned", "ingested", "triaged"] or dry_run:
        print("\n📱 Step 5/5: Format Alert")
        success, error = run_step(
            "Format Alert",
            ["python3", "scripts/format_alert.py", "--project", project],
            dry_run
        )
        
        if not success and not dry_run:
            update_target_status(queue_path, target_id, "failed_format", error)
            return False, "format_failed"
        
        if not dry_run:
            update_target_status(queue_path, target_id, "reviewed")
    else:
        print("\n📱 Step 5/5: Format Alert [SKIPPED - already done]")
    
    # Optional: Send Telegram
    if send_telegram and not dry_run:
        print("\n📤 Optional: Send Telegram")
        success, error = run_step(
            "Send Telegram",
            ["python3", "scripts/send_telegram.py"],
            dry_run
        )
        
        if not success:
            print("   ⚠️  Telegram send failed, but pipeline completed")
    
    print("\n" + "=" * 60)
    print("✅ Pipeline Completed")
    print("=" * 60)
    
    if not dry_run:
        print(f"\n📁 Output files:")
        print(f"   Cases: data/cases/{project}_cases_*.json")
        print(f"   Triage: data/triage/{project}_triage_*.json")
        print(f"   Alerts: data/triage/telegram_ready_*.txt")
    
    return True, None


def main():
    """主函数"""
    args = parse_args()
    
    print("🚀 Target Pipeline Runner")
    print("=" * 60)
    
    # 1. 查找 queue
    queue_path = find_latest_queue()
    if not queue_path:
        print("❌ No target queue found")
        print("   Run: python3 scripts/fetch_targets.py")
        return 1
    
    queue_data = load_queue(queue_path)
    if not queue_data:
        print("❌ Failed to load queue")
        return 1
    
    # 2. 确定 target
    if args.target_id:
        target = find_target(queue_data, args.target_id)
        if not target:
            print(f"❌ Target not found: {args.target_id}")
            return 1
    else:
        target = find_next_ready_target(queue_data)
        if not target:
            print("❌ No ready targets found")
            print("   All targets are processed or skipped")
            return 1
    
    # 3. 检查是否需要跳过
    current_status = target.get("status", "ready")
    if current_status.startswith("failed_") and args.skip_if_failed:
        print(f"⏭️  Skipping failed target: {target.get('target_id')}")
        print(f"   Previous failure: {current_status}")
        return 0
    
    # 4. 执行 pipeline
    success, error = run_pipeline(
        target, 
        queue_path, 
        dry_run=args.dry_run,
        send_telegram=args.send_telegram
    )
    
    if success:
        print("\n📌 Next steps:")
        print(f"   1. Review cases: cat data/cases/{target.get('project', 'unknown')}_cases_*.json")
        print(f"   2. Update status if needed:")
        print(f"      python3 scripts/update_target_status.py --target-id {target.get('target_id')} --status skipped")
        print(f"   3. Run next target: python3 scripts/run_target_pipeline.py")
        return 0
    else:
        print(f"\n❌ Pipeline failed at step: {error}")
        print("\n📌 To retry:")
        print(f"   python3 scripts/run_target_pipeline.py --target-id {target.get('target_id')}")
        print("\n   Or mark as skipped:")
        print(f"   python3 scripts/update_target_status.py --target-id {target.get('target_id')} --status skipped")
        return 1


if __name__ == "__main__":
    exit(main())
