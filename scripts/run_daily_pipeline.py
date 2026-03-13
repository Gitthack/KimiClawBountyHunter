#!/usr/bin/env python3
"""
run_daily_pipeline.py
每日自动扫描 pipeline

读取 daily_targets.json，自动完成：
- clone
- scan
- triage
- generate report
- send telegram

用法：
  python3 scripts/run_daily_pipeline.py
  python3 scripts/run_daily_pipeline.py --input data/incoming/daily_targets_20260311.json
"""

import argparse
import json
import os
import subprocess
from datetime import datetime
from pathlib import Path

# Telegram 配置
TELEGRAM_BOT_TOKEN = "8688987151:AAG6Zs2s8P4vFMemS8pOLDOLJvGHuZ2ktfI"
TELEGRAM_CHAT_ID = "5033286881"


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Run daily bounty pipeline")
    parser.add_argument("--input", "-i", help="Input daily targets JSON file")
    parser.add_argument("--output-dir", "-o", default="data/incoming", help="Output directory")
    parser.add_argument("--max-targets", "-n", type=int, default=3, help="Max targets to process")
    parser.add_argument("--notify", action="store_true", help="Send Telegram notification after triage")
    return parser.parse_args()


def find_daily_targets_file(input_dir="data/incoming"):
    """查找最新的 daily targets 文件"""
    if not os.path.exists(input_dir):
        return None
    
    files = [f for f in os.listdir(input_dir) if f.startswith("daily_targets_") and f.endswith(".json")]
    if not files:
        return None
    
    files.sort(reverse=True)
    return os.path.join(input_dir, files[0])


def load_json(filepath):
    """加载 JSON 文件"""
    try:
        with open(filepath, "r") as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Error loading {filepath}: {e}")
        return None


def run_command(cmd, timeout=300):
    """运行命令"""
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "Timeout"
    except Exception as e:
        return False, "", str(e)


def clone_repo(repo_url, project_name):
    """克隆仓库"""
    repo_dir = f"data/repos/{project_name}"
    
    if os.path.exists(repo_dir):
        print(f"   📁 Repo already exists: {repo_dir}")
        return repo_dir
    
    print(f"   📥 Cloning {project_name}...")
    cmd = f"python3 scripts/clone_repo.py --url {repo_url} --dir {repo_dir} --execute"
    success, stdout, stderr = run_command(cmd, timeout=180)
    
    if success:
        print(f"   ✅ Cloned successfully")
        
        # 备份 README（可选，失败不影响主流程）
        print(f"   📄 Backing up README...")
        backup_cmd = f"python3 scripts/backup_repo_readme.py --project {project_name} --repo-dir {repo_dir} --repo-url {repo_url}"
        backup_success, backup_stdout, backup_stderr = run_command(backup_cmd, timeout=60)
        
        if backup_success:
            print(f"   ✅ README backed up")
        else:
            print(f"   ⚠️  README backup warning: {backup_stderr[:100] if backup_stderr else 'Unknown'}")
        
        return repo_dir
    else:
        print(f"   ❌ Clone failed: {stderr[:200]}")
        return None


def scan_repo(project_name, repo_dir):
    """扫描仓库"""
    print(f"   🔍 Scanning {project_name}...")
    
    # 设置 PATH 包含 foundry
    env_path = os.environ.get("PATH", "")
    if "/root/.foundry/bin" not in env_path:
        os.environ["PATH"] = f"/root/.foundry/bin:{env_path}"
    
    cmd = f"python3 scripts/run_scan.py --project {project_name} --repo-dir {repo_dir}"
    success, stdout, stderr = run_command(cmd, timeout=300)
    
    if success:
        print(f"   ✅ Scan completed")
        return True
    else:
        print(f"   ❌ Scan failed: {stderr[:200]}")
        return False


def ingest_scan(project_name):
    """导入扫描结果"""
    print(f"   📥 Ingesting scan results...")
    
    # 查找扫描输出文件
    scan_file = f"data/incoming/{project_name}_slither.json"
    if not os.path.exists(scan_file):
        # 尝试 truncated 版本
        scan_file = f"data/incoming/{project_name}_slither_truncated.json"
        if not os.path.exists(scan_file):
            print(f"   ❌ Scan file not found")
            return False
    
    cmd = f"python3 scripts/ingest_scan.py --input {scan_file} --project {project_name}"
    success, stdout, stderr = run_command(cmd, timeout=60)
    
    if success:
        print(f"   ✅ Ingested successfully")
        return True
    else:
        print(f"   ❌ Ingest failed: {stderr[:200]}")
        return False


def triage_findings(project_name):
    """Triage findings"""
    print(f"   🎯 Running triage...")
    
    cmd = f"python3 scripts/triage_findings.py --project {project_name}"
    success, stdout, stderr = run_command(cmd, timeout=120)
    
    if success:
        print(f"   ✅ Triage completed")
        # 解析 triage 结果
        return parse_triage_result(stdout + stderr)
    else:
        print(f"   ❌ Triage failed: {stderr[:200]}")
        return None


def parse_triage_result(output):
    """解析 triage 输出结果"""
    result = {
        "total_findings": 0,
        "needs_review": 0,
        "candidate": 0,
        "observation": 0,
        "top_findings": []
    }
    
    # 解析统计信息
    for line in output.split('\n'):
        if "Raw findings:" in line:
            try:
                result["total_findings"] = int(line.split(":")[1].strip())
            except:
                pass
        elif "needs_review:" in line:
            try:
                result["needs_review"] = int(line.split(":")[1].strip())
            except:
                pass
        elif "candidate:" in line:
            try:
                result["candidate"] = int(line.split(":")[1].strip())
            except:
                pass
        elif "observation:" in line:
            try:
                result["observation"] = int(line.split(":")[1].strip())
            except:
                pass
    
    return result


def send_telegram_notification(project_name):
    """调用 send_telegram.py 发送通知"""
    print("\n📱 Sending Telegram notification...")
    
    # 先格式化 alert
    format_cmd = f"python3 scripts/format_alert.py --project {project_name}"
    success, stdout, stderr = run_command(format_cmd, timeout=30)
    
    if not success:
        print(f"   ❌ Format alert failed: {stderr[:200]}")
        return False
    
    # 发送消息
    send_cmd = "python3 scripts/send_telegram.py"
    success, stdout, stderr = run_command(send_cmd, timeout=30)
    
    if success:
        print("   ✅ Telegram notification sent")
        return True
    else:
        print(f"   ❌ Send failed: {stderr[:200]}")
        return False


def send_telegram_report(results):
    """发送 Telegram 日报"""
    print("\n📱 Sending Telegram report...")
    
    date_str = datetime.now().strftime("%Y-%m-%d")
    
    # 构建消息
    message = f"""🎯 <b>Daily Bounty Radar</b> - {date_str}

📊 <b>Scan Summary</b>
Targets processed: {len(results)}

"""
    
    for i, result in enumerate(results, 1):
        status_emoji = "✅" if result["success"] else "❌"
        message += f"""
{status_emoji} <b>{i}. {result['project']}</b>
   Protocol: {result.get('protocol_type', 'unknown')}
   Score: {result.get('score', 'N/A')}
"""
        
        if result["success"] and result.get("triage"):
            triage = result["triage"]
            message += f"""   Findings: {triage['total_findings']}
   🔴 needs_review: {triage['needs_review']}
   🟡 candidate: {triage['candidate']}
   ⚪ observation: {triage['observation']}
"""
        else:
            message += f"   Status: {result.get('error', 'Failed')}\n"
    
    message += """
📌 <b>Next Steps:</b>
• Review 🔴 needs_review findings
• Check case details in data/cases/
• Prioritize high-score protocols
"""
    
    # 使用 send_telegram.py 发送
    send_cmd = f"python3 scripts/send_telegram.py --message '{message}'"
    success, stdout, stderr = run_command(send_cmd, timeout=30)
    
    if success and "sent" in (stdout + stderr).lower():
        print("   ✅ Telegram report sent")
        return True
    else:
        print(f"   ⚠️  Telegram report skipped or failed")
        return False


def save_report(results, output_dir):
    """保存报告"""
    report_file = os.path.join(output_dir, f"daily_report_{datetime.now().strftime('%Y%m%d')}.json")
    
    report_data = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "generated_at": datetime.now().isoformat(),
        "total_targets": len(results),
        "successful": len([r for r in results if r["success"]]),
        "failed": len([r for r in results if not r["success"]]),
        "results": results
    }
    
    with open(report_file, "w") as f:
        json.dump(report_data, f, indent=2)
    
    print(f"\n💾 Report saved: {report_file}")
    return report_file


def main():
    """主函数"""
    args = parse_args()
    
    print("=" * 70)
    print("🚀 Daily Bounty Pipeline")
    print("=" * 70)
    print(f"Max targets: {args.max_targets}")
    print()
    
    # 查找输入文件
    if args.input:
        input_file = args.input
    else:
        input_file = find_daily_targets_file()
    
    if not input_file or not os.path.exists(input_file):
        print("❌ No daily targets file found")
        print("   Run: python3 scripts/select_daily_targets.py")
        return 1
    
    print(f"📂 Loading: {input_file}")
    data = load_json(input_file)
    if not data:
        return 1
    
    targets = data.get("targets", [])[:args.max_targets]
    print(f"   Targets to process: {len(targets)}")
    print()
    
    if not targets:
        print("⚠️  No targets to process")
        return 0
    
    # 处理每个目标
    results = []
    
    for i, target in enumerate(targets, 1):
        print(f"\n{'='*70}")
        print(f"🎯 Processing {i}/{len(targets)}: {target['project']}")
        print("=" * 70)
        
        result = {
            "project": target["project"],
            "repo_url": target["repo_url"],
            "protocol_type": target.get("protocol_type", "unknown"),
            "score": target.get("score"),
            "reason": target.get("reason"),
            "success": False,
            "error": None,
            "triage": None
        }
        
        # Step 1: Clone
        repo_dir = clone_repo(target["repo_url"], target["project"])
        if not repo_dir:
            result["error"] = "Clone failed"
            results.append(result)
            continue
        
        # Step 2: Scan
        if not scan_repo(target["project"], repo_dir):
            result["error"] = "Scan failed"
            results.append(result)
            continue
        
        # Step 3: Ingest
        if not ingest_scan(target["project"]):
            result["error"] = "Ingest failed"
            results.append(result)
            continue
        
        # Step 4: Triage
        triage = triage_findings(target["project"])
        if triage:
            result["triage"] = triage
            result["success"] = True
            
            # 如果启用了通知且有 needs_review finding，发送 Telegram 通知
            if args.notify and triage.get("needs_review", 0) > 0:
                send_telegram_notification(target["project"])
        else:
            result["error"] = "Triage failed"
        
        results.append(result)
    
    # 生成报告
    print("\n" + "=" * 70)
    print("📊 Pipeline Summary")
    print("=" * 70)
    
    successful = len([r for r in results if r["success"]])
    failed = len([r for r in results if not r["success"]])
    
    print(f"\nTotal: {len(results)} | ✅ Success: {successful} | ❌ Failed: {failed}")
    
    for r in results:
        status = "✅" if r["success"] else "❌"
        print(f"{status} {r['project']}: {r.get('error', 'OK')}")
    
    # 保存报告
    save_report(results, args.output_dir)
    
    # 发送 Telegram 报告（如果启用了通知）
    if args.notify:
        send_telegram_report(results)
    
    print("\n" + "=" * 70)
    print("✅ Daily pipeline complete")
    print("=" * 70)
    
    return 0


if __name__ == "__main__":
    exit(main())
