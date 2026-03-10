#!/usr/bin/env python3
"""
show_daily_summary.py
在终端显示每日摘要的简洁版本。

支持：
- 显示最新日报
- 按日期查看
- 按协议类型过滤
"""

import argparse
import json
import os
from pathlib import Path


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Show daily summary in terminal")
    parser.add_argument("--date", "-d", help="Date to show (YYYYMMDD, default: latest)")
    parser.add_argument("--protocol-type", "-p", help="Filter by protocol type")
    parser.add_argument("--reports-dir", "-r", default="data/reports", help="Reports directory")
    return parser.parse_args()


def find_summary_file(reports_dir, date_str=None):
    """查找摘要文件"""
    if not os.path.exists(reports_dir):
        return None
    
    if date_str:
        # 查找特定日期
        filename = f"daily_summary_{date_str}.json"
        filepath = os.path.join(reports_dir, filename)
        if os.path.exists(filepath):
            return filepath
        return None
    else:
        # 查找最新的
        files = [f for f in os.listdir(reports_dir) 
                 if f.startswith("daily_summary_") and f.endswith(".json")]
        if not files:
            return None
        files.sort(reverse=True)
        return os.path.join(reports_dir, files[0])


def load_summary(filepath):
    """加载摘要"""
    try:
        with open(filepath, "r") as f:
            return json.load(f)
    except:
        return None


def format_date(date_str):
    """格式化日期显示"""
    if len(date_str) == 8:
        return f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:]}"
    return date_str


def display_summary(summary_data, protocol_filter=None):
    """显示摘要"""
    date_str = summary_data.get("date", "unknown")
    generated = summary_data.get("generated_at", "unknown")[:19]
    
    print("\n" + "=" * 70)
    print(f"📊 Daily Operations Summary - {format_date(date_str)}")
    print("=" * 70)
    print(f"Generated: {generated}")
    
    if protocol_filter:
        print(f"Filter: protocol_type={protocol_filter}")
    print()
    
    # Target Stats
    target_stats = summary_data.get("target_stats", {})
    if target_stats:
        print("🎯 TARGET PROCESSING")
        print("-" * 70)
        print(f"Total Targets: {target_stats.get('total_targets', 0)}")
        print()
        
        # Status breakdown
        status_data = target_stats.get("status_breakdown", {})
        if status_data:
            print("Status Breakdown:")
            
            # 定义顺序和 emoji
            status_order = [
                ("ready", "⏳"),
                ("cloned", "📦"),
                ("scanned", "🔍"),
                ("triaged", "🎯"),
                ("reviewed", "✅"),
                ("skipped", "⏭️"),
                ("failed_clone", "❌"),
                ("failed_scan", "❌"),
                ("failed_ingest", "❌"),
                ("failed_triage", "❌")
            ]
            
            for status, emoji in status_order:
                if status in status_data:
                    count = status_data[status]
                    pct = (count / target_stats.get('total_targets', 1)) * 100
                    bar = "█" * int(pct / 5)
                    print(f"  {emoji} {status:15} {count:3} ({pct:5.1f}%) {bar}")
        
        # Protocol breakdown
        protocol_data = target_stats.get('protocol_breakdown', {})
        if protocol_data and not protocol_filter:
            print("\nProtocol Types:")
            for protocol, count in sorted(protocol_data.items(), key=lambda x: x[1], reverse=True):
                print(f"  - {protocol}: {count}")
        
        # Failed targets
        failed = target_stats.get('failed_targets', [])
        if failed:
            print(f"\n⚠️  Failed Targets ({len(failed)}):")
            for ft in failed[:5]:  # 最多显示5个
                print(f"  - {ft.get('target_id', 'unknown')}: {ft.get('status', 'unknown')}")
            if len(failed) > 5:
                print(f"    ... and {len(failed) - 5} more")
        
        print()
    
    # Case Stats
    case_stats = summary_data.get("case_stats", {})
    if case_stats:
        print("🔍 CASE ANALYSIS")
        print("-" * 70)
        print(f"New Cases: {case_stats.get('total_new_cases', 0)}")
        print(f"False Positives: {case_stats.get('false_positive_count', 0)}")
        
        # False positive rate
        total_cases = case_stats.get('total_new_cases', 0)
        fp_count = case_stats.get('false_positive_count', 0)
        if total_cases > 0:
            fp_rate = (fp_count / total_cases) * 100
            print(f"FP Rate: {fp_rate:.1f}%")
        
        # Severity breakdown
        severity_data = case_stats.get('severity_breakdown', {})
        if severity_data:
            print("\nSeverity Distribution:")
            for sev, count in sorted(severity_data.items(), 
                                    key=lambda x: {'high': 3, 'medium': 2, 'low': 1}.get(x[0], 0),
                                    reverse=True):
                emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(sev, "⚪")
                print(f"  {emoji} {sev:10} {count}")
        
        # Top 5 findings
        top_5 = case_stats.get('top_5_findings', [])
        if top_5:
            print("\nTop 5 Findings:")
            for i, finding in enumerate(top_5, 1):
                title = finding.get('title', 'Untitled')[:50]
                score = finding.get('score', 0)
                conf = finding.get('confidence', 'unknown')
                sev = finding.get('severity', 'unknown')
                print(f"  {i}. [{score}] {title}... ({conf}, {sev})")
        
        # Most common checks
        checks = case_stats.get('most_common_checks', {})
        if checks:
            print("\nMost Common Checks:")
            for check, count in list(checks.items())[:5]:
                print(f"  - {check}: {count}")
        
        print()
    
    # Triage Stats
    triage_stats = summary_data.get("triage_stats", {})
    if triage_stats:
        depri = triage_stats.get('deprioritized_count', 0)
        if depri > 0:
            print("📉 TRIAGE")
            print("-" * 70)
            print(f"Deprioritized Findings: {depri}")
            print("(Noise registry helped reduce false positives)")
            print()
    
    # Noise Registry
    noise_stats = summary_data.get("noise_stats", {})
    if noise_stats:
        print("📚 NOISE REGISTRY")
        print("-" * 70)
        print(f"Total Patterns: {noise_stats.get('total_noise_patterns', 0)}")
        
        noise_checks = noise_stats.get('noise_by_check', [])
        if noise_checks:
            print("\nMost Common Noise Types:")
            for check, count in noise_checks[:5]:
                print(f"  - {check}: {count}")
        print()
    
    # Value Metrics
    print("💡 VALUE INDICATORS")
    print("-" * 70)
    
    metrics = []
    
    # Processing rate
    if target_stats and target_stats.get('total_targets', 0) > 0:
        reviewed = target_stats.get('status_breakdown', {}).get('reviewed', 0)
        total = target_stats.get('total_targets', 1)
        rate = (reviewed / total) * 100
        metrics.append(("Processing Rate", f"{rate:.1f}%", rate > 50))
    
    # Quality signal (lower FP rate is better)
    if case_stats and case_stats.get('total_new_cases', 0) > 0:
        fp_rate = (case_stats.get('false_positive_count', 0) / case_stats.get('total_new_cases', 1)) * 100
        metrics.append(("False Positive Rate", f"{fp_rate:.1f}%", fp_rate < 40))
    
    # Failure rate
    if target_stats and target_stats.get('total_targets', 0) > 0:
        failed_count = sum(1 for s in target_stats.get('status_breakdown', {}).keys() if s.startswith('failed_'))
        total = target_stats.get('total_targets', 1)
        fail_rate = (failed_count / total) * 100
        metrics.append(("Failure Rate", f"{fail_rate:.1f}%", fail_rate < 20))
    
    for name, value, good in metrics:
        status = "✅" if good else "⚠️"
        print(f"  {status} {name:20} {value}")
    
    print()
    print("=" * 70)
    
    # Recommendations
    print("\n📋 RECOMMENDATIONS")
    print("-" * 70)
    
    recs = []
    
    if target_stats:
        failed = target_stats.get('failed_targets', [])
        if failed:
            recs.append(f"• Retry {len(failed)} failed targets")
    
    if case_stats and case_stats.get('false_positive_count', 0) > case_stats.get('total_new_cases', 1) * 0.5:
        recs.append("• Review false_positive patterns - rate seems high")
    
    if triage_stats and triage_stats.get('deprioritized_count', 0) > 0:
        recs.append("• Noise registry is working - review accuracy")
    
    if not recs:
        recs.append("• Continue current workflow")
        recs.append("• Review top 5 findings for manual inspection")
    
    for rec in recs:
        print(f"  {rec}")
    
    print()


def main():
    """主函数"""
    args = parse_args()
    
    print("📊 Daily Summary Viewer")
    print("=" * 70)
    
    # 查找摘要文件
    summary_file = find_summary_file(args.reports_dir, args.date)
    if not summary_file:
        print(f"❌ No summary found")
        if args.date:
            print(f"   Date: {args.date}")
        print(f"   Run: python3 scripts/generate_daily_summary.py --date {args.date or 'YYYYMMDD'}")
        return 1
    
    print(f"📄 Loading: {summary_file}")
    
    # 加载并显示
    summary_data = load_summary(summary_file)
    if not summary_data:
        print("❌ Failed to load summary")
        return 1
    
    display_summary(summary_data, args.protocol_type)
    
    return 0


if __name__ == "__main__":
    exit(main())
