#!/usr/bin/env python3
"""
Phase 17: System Health Check
快速巡检 bounty radar 系统今天是否真正运行
"""

import os
import json
from datetime import datetime, date
from pathlib import Path

WORKSPACE = Path("/root/.openclaw/workspace")
TODAY = date.today().strftime("%Y-%m-%d")
YESTERDAY = (date.today() - __import__('datetime').timedelta(days=1)).strftime("%Y-%m-%d")

def check_file_exists(path):
    """Check if file exists and return status"""
    full_path = WORKSPACE / path
    if full_path.exists():
        return True, full_path.stat().st_mtime
    return False, None

def get_file_mod_date(path):
    """Get file modification date"""
    full_path = WORKSPACE / path
    if full_path.exists():
        mtime = full_path.stat().st_mtime
        return datetime.fromtimestamp(mtime).strftime("%Y-%m-%d")
    return None

def check_bounty_discovery():
    """Check 1: Today bounty discovery"""
    bounty_file = WORKSPACE / "data" / "incoming" / "bounty_repos.json"
    
    if not bounty_file.exists():
        return {
            "status": "🔴",
            "status_text": "未运行",
            "details": "文件不存在",
            "ok": False
        }
    
    mod_date = get_file_mod_date(bounty_file)
    
    # 尝试统计 repos
    try:
        with open(bounty_file) as f:
            content = f.read()
            repo_count = content.count('"full_name"')
    except:
        repo_count = 0
    
    if mod_date == TODAY:
        return {
            "status": "🟢",
            "status_text": "今日已运行",
            "details": f"发现 {repo_count} 个 repos",
            "ok": True,
            "count": repo_count
        }
    elif mod_date == YESTERDAY:
        return {
            "status": "🟡",
            "status_text": "昨日运行",
            "details": f"共 {repo_count} 个 repos",
            "ok": False
        }
    else:
        return {
            "status": "🔴",
            "status_text": "未运行",
            "details": f"最后: {mod_date}",
            "ok": False
        }

def check_target_selection():
    """Check 2: Today target selection"""
    target_file = WORKSPACE / "data" / "incoming" / f"daily_targets_{TODAY}.json"
    
    if not target_file.exists():
        return {
            "status": "🔴",
            "status_text": "未生成",
            "details": f"{target_file.name} 不存在",
            "ok": False
        }
    
    # 统计 targets
    try:
        with open(target_file) as f:
            data = json.load(f)
            if isinstance(data, list):
                target_count = len(data)
                top_target = data[0].get('project', 'N/A') if data else 'N/A'
            else:
                target_count = len(data.get('targets', []))
                top_target = data.get('targets', [{}])[0].get('project', 'N/A') if data.get('targets') else 'N/A'
    except:
        target_count = 0
        top_target = 'N/A'
    
    return {
        "status": "🟢",
        "status_text": "正常",
        "details": f"选中 {target_count} 个 targets",
        "ok": True,
        "count": target_count,
        "top": top_target
    }

def check_pipeline_run():
    """Check 3: Today pipeline run"""
    triage_dir = WORKSPACE / "data" / "triage"
    cases_dir = WORKSPACE / "data" / "cases"
    
    # 查找今日文件
    today_triage = 0
    today_cases = 0
    
    if triage_dir.exists():
        for f in triage_dir.glob("*.json"):
            if f.stat().st_mtime >= datetime.strptime(TODAY, "%Y-%m-%d").timestamp():
                today_triage += 1
    
    if cases_dir.exists():
        for f in cases_dir.glob("case_*.json"):
            if f.stat().st_mtime >= datetime.strptime(TODAY, "%Y-%m-%d").timestamp():
                today_cases += 1
    
    if today_triage > 0 or today_cases > 0:
        return {
            "status": "🟢",
            "status_text": "已运行",
            "details": f"今日 triage: {today_triage} 文件 | cases: {today_cases} 个",
            "ok": True,
            "triage_count": today_triage,
            "cases_count": today_cases
        }
    
    # 检查是否有历史文件
    any_triage = len(list(triage_dir.glob("*.json"))) if triage_dir.exists() else 0
    
    if any_triage > 0:
        return {
            "status": "🟡",
            "status_text": "只有旧文件",
            "details": f"今日: 0 triage, 0 cases | 历史: {any_triage} 文件",
            "ok": False
        }
    
    return {
        "status": "🔴",
        "status_text": "没有运行",
        "details": "无任何 triage 文件",
        "ok": False
    }

def check_telegram():
    """Check 4: Telegram notification"""
    log_file = WORKSPACE / "logs" / "telegram_send.log"
    
    if not log_file.exists():
        return {
            "status": "🔴",
            "status_text": "未发送",
            "details": "无日志文件",
            "ok": False
        }
    
    # 检查今日记录
    try:
        with open(log_file) as f:
            lines = f.readlines()
            today_lines = [l for l in lines if TODAY in l]
            yesterday_lines = [l for l in lines if YESTERDAY in l]
            
            if today_lines:
                last_send = today_lines[-1].strip()
                return {
                    "status": "🟢",
                    "status_text": "今日已发送",
                    "details": f"最近: {last_send[:19]}",
                    "ok": True
                }
            elif yesterday_lines:
                last_send = yesterday_lines[-1].strip()
                return {
                    "status": "🟡",
                    "status_text": "昨日发送",
                    "details": f"最后: {last_send[:19]}",
                    "ok": False
                }
    except:
        pass
    
    return {
        "status": "🔴",
        "status_text": "未发送",
        "details": "无今日记录",
        "ok": False
    }

def check_daily_report():
    """Check 5: Daily report"""
    report_file = WORKSPACE / "data" / f"daily_report_{TODAY}.json"
    
    if not report_file.exists():
        return {
            "status": "🔴",
            "status_text": "未生成",
            "details": f"daily_report_{TODAY}.json 不存在",
            "ok": False
        }
    
    # 统计项目数量
    try:
        with open(report_file) as f:
            data = json.load(f)
            if isinstance(data, list):
                project_count = len(data)
            else:
                project_count = len(data.get('projects', []))
    except:
        project_count = 0
    
    return {
        "status": "🟢",
        "status_text": "正常",
        "details": f"扫描项目: {project_count}",
        "ok": True,
        "count": project_count
    }

def generate_health_report(checks):
    """Generate health report markdown"""
    health_dir = WORKSPACE / "data" / "health"
    health_dir.mkdir(parents=True, exist_ok=True)
    
    report_file = health_dir / f"health_report_{TODAY}.md"
    
    ok_count = sum(1 for c in checks if c["ok"])
    total = len(checks)
    
    if ok_count == total:
        overall = "🟢 FULLY RUNNING"
    elif ok_count == 0:
        overall = "🔴 NOT RUNNING"
    else:
        overall = "🟡 PARTIAL RUN"
    
    content = f"""# System Health Report

**Date:** {TODAY}  
**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}  
**Overall Status:** {overall}

---

## Component Status

| Check | Status | Details |
|-------|--------|---------|
"""
    
    for check in checks:
        content += f"| {check['name']} | {check['status']} {check['status_text']} | {check['details']} |\n"
    
    content += f"""
---

## Summary

- **Passing:** {ok_count}/{total}
- **Failing:** {total - ok_count}/{total}

"""
    
    if ok_count < total:
        content += "## Required Actions\n\n"
        for check in checks:
            if not check["ok"]:
                content += f"- [ ] Fix: {check['name']} - {check['details']}\n"
        content += "\n"
    
    content += f"""---

*Auto-generated by system_health_check.py*
"""
    
    with open(report_file, 'w') as f:
        f.write(content)
    
    return report_file

def main():
    print("═" * 60)
    print("  📊 BOUNTY RADAR - DAILY SYSTEM STATUS CHECK")
    print("═" * 60)
    print(f"\n📅 Today: {TODAY}\n")
    
    # Run all checks
    checks = []
    
    print("1️⃣  BOUNTY DISCOVERY")
    print("-" * 60)
    result = check_bounty_discovery()
    checks.append({"name": "Bounty Discovery", **result})
    print(f"   {result['status']} {result['status_text']}")
    print(f"   {result['details']}\n")
    
    print("2️⃣  TARGET SELECTION")
    print("-" * 60)
    result = check_target_selection()
    checks.append({"name": "Target Selection", **result})
    print(f"   {result['status']} {result['status_text']}")
    print(f"   {result['details']}\n")
    
    print("3️⃣  PIPELINE RUN")
    print("-" * 60)
    result = check_pipeline_run()
    checks.append({"name": "Pipeline Run", **result})
    print(f"   {result['status']} {result['status_text']}")
    print(f"   {result['details']}\n")
    
    print("4️⃣  TELEGRAM NOTIFICATION")
    print("-" * 60)
    result = check_telegram()
    checks.append({"name": "Telegram", **result})
    print(f"   {result['status']} {result['status_text']}")
    print(f"   {result['details']}\n")
    
    print("5️⃣  DAILY REPORT")
    print("-" * 60)
    result = check_daily_report()
    checks.append({"name": "Daily Report", **result})
    print(f"   {result['status']} {result['status_text']}")
    print(f"   {result['details']}\n")
    
    # Overall status
    print("═" * 60)
    print("  📋 SYSTEM STATUS SUMMARY")
    print("═" * 60)
    print()
    
    ok_count = sum(1 for c in checks if c["ok"])
    total = len(checks)
    
    if ok_count == total:
        overall = "🟢 FULLY RUNNING"
        print(f"   System Status: {overall}")
        print()
        print("   ✅ 所有组件今日正常运行")
    elif ok_count == 0:
        overall = "🔴 NOT RUNNING"
        print(f"   System Status: {overall}")
        print()
        print("   ❌ 系统今日未运行")
        print()
        print("   🔧 修复步骤:")
        print("      ./scripts/run_daily.sh")
    else:
        overall = "🟡 PARTIAL RUN"
        print(f"   System Status: {overall}")
        print()
        print("   ⚠️  部分组件未运行")
        print()
        
        for check in checks:
            if not check["ok"]:
                print(f"   ❌ {check['name']}: {check['status_text']}")
    
    print()
    
    # Generate health report
    report_file = generate_health_report(checks)
    print(f"📄 Health report: {report_file}")
    
    print("═" * 60)

if __name__ == "__main__":
    main()
