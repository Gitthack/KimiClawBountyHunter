#!/usr/bin/env python3
"""
generate_daily_summary.py
生成每日运营摘要，汇总当天 bounty triage 工作流结果。

输出：
- data/reports/daily_summary_YYYYMMDD.json
- data/reports/daily_summary_YYYYMMDD.md
"""

import argparse
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from collections import Counter


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Generate daily summary report")
    parser.add_argument("--date", "-d", help="Date to summarize (YYYYMMDD, default: today)")
    parser.add_argument("--output-dir", "-o", default="data/reports", help="Output directory")
    return parser.parse_args()


def get_date_str(date_arg=None):
    """获取日期字符串"""
    if date_arg:
        return date_arg
    return datetime.now().strftime("%Y%m%d")


def find_files_by_date(directory, pattern, date_str):
    """查找特定日期的文件"""
    if not os.path.exists(directory):
        return []
    
    files = []
    for f in os.listdir(directory):
        if date_str in f and pattern in f:
            files.append(os.path.join(directory, f))
    return files


def load_json_file(filepath):
    """加载 JSON 文件"""
    try:
        with open(filepath, "r") as f:
            return json.load(f)
    except:
        return None


def analyze_target_queue(date_str):
    """分析 target queue"""
    queue_files = find_files_by_date("data/incoming", "targets_queue_", date_str)
    
    if not queue_files:
        return None
    
    # 取最新的
    queue_file = sorted(queue_files)[-1]
    queue_data = load_json_file(queue_file)
    
    if not queue_data:
        return None
    
    targets = queue_data.get("targets", [])
    
    # 统计各状态
    status_counts = Counter(t.get("status", "ready") for t in targets)
    
    # 统计各协议类型
    protocol_counts = Counter(t.get("protocol_type", "unknown") for t in targets)
    
    # 统计各来源
    source_counts = Counter(t.get("source_name", "unknown") for t in targets)
    
    # 识别失败项目
    failed_targets = [t for t in targets if t.get("status", "").startswith("failed_")]
    
    return {
        "total_targets": len(targets),
        "status_breakdown": dict(status_counts),
        "protocol_breakdown": dict(protocol_counts),
        "source_breakdown": dict(source_counts),
        "failed_targets": [
            {
                "target_id": t.get("target_id"),
                "project": t.get("project"),
                "status": t.get("status"),
                "notes": t.get("status_notes", "")[-200:] if t.get("status_notes") else ""
            }
            for t in failed_targets
        ]
    }


def analyze_cases(date_str):
    """分析 case 文件"""
    case_files = find_files_by_date("data/cases", "_cases_", date_str)
    
    all_cases = []
    total_new_cases = 0
    total_false_positive = 0
    
    for case_file in case_files:
        case_data = load_json_file(case_file)
        if not case_data:
            continue
        
        cases = case_data.get("cases", [])
        total_new_cases += len(cases)
        
        for case in cases:
            all_cases.append(case)
            if case.get("status") == "false_positive":
                total_false_positive += 1
    
    if not all_cases:
        return None
    
    # 统计各置信度
    confidence_counts = Counter(c.get("confidence", "unknown") for c in all_cases)
    
    # 统计各严重性
    severity_counts = Counter(c.get("severity", "unknown") for c in all_cases)
    
    # 统计各 check 类型
    check_counts = Counter(c.get("check", "unknown") for c in all_cases)
    
    # 统计各协议类型（从 project 推断）
    # 这里简化处理，实际可以从 watchlist 查询
    
    # Top 5 highest score
    sorted_cases = sorted(all_cases, key=lambda x: x.get("score", 0), reverse=True)
    top_5 = [
        {
            "case_id": c.get("case_id"),
            "project": c.get("project"),
            "title": c.get("title", "")[:80],
            "score": c.get("score", 0),
            "confidence": c.get("confidence"),
            "severity": c.get("severity"),
            "location": c.get("location")
        }
        for c in sorted_cases[:5]
    ]
    
    return {
        "total_new_cases": total_new_cases,
        "false_positive_count": total_false_positive,
        "confidence_breakdown": dict(confidence_counts),
        "severity_breakdown": dict(severity_counts),
        "top_5_findings": top_5,
        "most_common_checks": dict(check_counts.most_common(5))
    }


def analyze_triage(date_str):
    """分析 triage 输出"""
    triage_files = find_files_by_date("data/triage", "_triage_", date_str)
    
    total_depriortized = 0
    
    for triage_file in triage_files:
        triage_data = load_json_file(triage_file)
        if not triage_data:
            continue
        
        # 检查是否有 deprioritized 标记
        for item in triage_data.get("triage_items", []):
            if item.get("deprioritized"):
                total_depriortized += 1
    
    return {
        "deprioritized_count": total_depriortized
    }


def analyze_score_stats(date_str):
    """分析当日评分统计"""
    case_files = find_files_by_date("data/cases", "_cases_", date_str)
    
    all_scores = []
    top_target = None
    
    for case_file in case_files:
        case_data = load_json_file(case_file)
        if not case_data:
            continue
        
        cases = case_data.get("cases", [])
        project = case_data.get("project", "unknown")
        
        for case in cases:
            score = case.get("score", 0)
            all_scores.append(score)
            
            # 跟踪最高分的 target
            if not top_target or score > top_target["score"]:
                top_target = {
                    "project": project,
                    "case_id": case.get("case_id"),
                    "title": case.get("title", "")[:60],
                    "score": score,
                    "confidence": case.get("confidence"),
                    "location": case.get("location")
                }
    
    if not all_scores:
        return None
    
    return {
        "avg_top_score": sum(all_scores) / len(all_scores),
        "max_score": max(all_scores),
        "min_score": min(all_scores),
        "highest_score_target": top_target
    }


def analyze_last_3_days_protocols(date_str):
    """分析最近 3 天最常出现的 protocol_type"""
    target_date = datetime.strptime(date_str, "%Y%m%d")
    protocol_counts = Counter()
    
    for i in range(3):
        check_date = (target_date - timedelta(days=i)).strftime("%Y%m%d")
        queue_files = find_files_by_date("data/incoming", "targets_queue_", check_date)
        
        for queue_file in queue_files:
            queue_data = load_json_file(queue_file)
            if queue_data:
                stats = queue_data.get("stats", {})
                protocols = stats.get("by_protocol_type", {})
                for proto, count in protocols.items():
                    protocol_counts[proto] += count
    
    return dict(protocol_counts.most_common())


def analyze_last_3_days_false_positives(date_str):
    """分析最近 3 天 false positive 最多的 check"""
    target_date = datetime.strptime(date_str, "%Y%m%d")
    fp_by_check = Counter()
    
    for i in range(3):
        check_date = (target_date - timedelta(days=i)).strftime("%Y%m%d")
        case_files = find_files_by_date("data/cases", "_cases_", check_date)
        
        for case_file in case_files:
            case_data = load_json_file(case_file)
            if case_data:
                cases = case_data.get("cases", [])
                for case in cases:
                    if case.get("status") == "false_positive":
                        check = case.get("check", "unknown")
                        fp_by_check[check] += 1
    
    return dict(fp_by_check.most_common(5))


def analyze_noise_registry():
    """分析 noise registry"""
    registry_path = "data/cases/noise_registry.json"
    
    if not os.path.exists(registry_path):
        return {"total_noise_patterns": 0}
    
    registry = load_json_file(registry_path)
    if not registry:
        return {"total_noise_patterns": 0}
    
    entries = registry.get("entries", [])
    
    return {
        "total_noise_patterns": len(entries),
        "noise_by_project": Counter(e.get("project") for e in entries),
        "noise_by_check": Counter(e.get("check") for e in entries).most_common(5)
    }
    """分析 noise registry"""
    registry_path = "data/cases/noise_registry.json"
    
    if not os.path.exists(registry_path):
        return {"total_noise_patterns": 0}
    
    registry = load_json_file(registry_path)
    if not registry:
        return {"total_noise_patterns": 0}
    
    entries = registry.get("entries", [])
    
    return {
        "total_noise_patterns": len(entries),
        "noise_by_project": Counter(e.get("project") for e in entries),
        "noise_by_check": Counter(e.get("check") for e in entries).most_common(5)
    }


def generate_markdown_summary(summary_data, date_str):
    """生成 Markdown 摘要"""
    date_display = f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:]}"
    
    md = f"""# Daily Operations Summary - {date_display}

## 📊 Overview

- **Date**: {date_display}
- **Generated**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

---

## 🎯 Target Processing

"""
    
    target_stats = summary_data.get("target_stats", {})
    if target_stats:
        md += f"""**Total Targets**: {target_stats.get('total_targets', 0)}

### Status Breakdown

| Status | Count |
|--------|-------|
"""
        for status, count in target_stats.get("status_breakdown", {}).items():
            emoji = {
                "ready": "⏳",
                "cloned": "📦",
                "scanned": "🔍",
                "triaged": "🎯",
                "reviewed": "✅",
                "skipped": "⏭️"
            }.get(status, "⚪")
            md += f"| {emoji} {status} | {count} |\n"
        
        md += "\n### Protocol Type Distribution\n\n"
        for protocol, count in target_stats.get("protocol_breakdown", {}).items():
            md += f"- {protocol}: {count}\n"
        
        if target_stats.get("failed_targets"):
            md += "\n### ⚠️ Failed Targets\n\n"
            for ft in target_stats["failed_targets"]:
                md += f"- `{ft['target_id']}` - {ft['status']}\n"
    else:
        md += "*No target data available*\n"
    
    md += "\n---\n\n## 🔍 Case Analysis\n\n"
    
    case_stats = summary_data.get("case_stats", {})
    if case_stats:
        md += f"""**New Cases**: {case_stats.get('total_new_cases', 0)}
**False Positives**: {case_stats.get('false_positive_count', 0)}

### Severity Distribution

| Severity | Count |
|----------|-------|
"""
        for sev, count in case_stats.get("severity_breakdown", {}).items():
            emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(sev, "⚪")
            md += f"| {emoji} {sev} | {count} |\n"
        
        md += "\n### Top 5 Findings\n\n"
        for i, finding in enumerate(case_stats.get("top_5_findings", []), 1):
            md += f"{i}. **{finding['title'][:60]}**...\n"
            md += f"   - Score: {finding['score']} | {finding['confidence']} | {finding['severity']}\n"
            md += f"   - Location: `{finding['location']}`\n\n"
        
        md += "### Most Common Checks\n\n"
        for check, count in case_stats.get("most_common_checks", {}).items():
            md += f"- {check}: {count}\n"
    else:
        md += "*No case data available*\n"
    
    md += "\n---\n\n## 📉 Noise Registry\n\n"
    
    noise_stats = summary_data.get("noise_stats", {})
    md += f"**Total Noise Patterns**: {noise_stats.get('total_noise_patterns', 0)}\n\n"
    
    if noise_stats.get("noise_by_check"):
        md += "### Most Common Noise Types\n\n"
        for check, count in noise_stats["noise_by_check"]:
            md += f"- {check}: {count}\n"
    
    triage_stats = summary_data.get("triage_stats", {})
    if triage_stats.get("deprioritized_count"):
        md += f"\n**Deprioritized Today**: {triage_stats['deprioritized_count']}\n"
    
    md += """
---

## 📊 Score Statistics

"""
    
    score_stats = summary_data.get("score_stats", {})
    if score_stats:
        md += f"""**Average Top Score**: {score_stats.get('avg_top_score', 0):.0f}
**Highest Score**: {score_stats.get('max_score', 0)}

### Highest Score Target

"""
        top_target = score_stats.get("highest_score_target")
        if top_target:
            md += f"""- **Project**: {top_target['project']}
- **Title**: {top_target['title']}
- **Score**: {top_target['score']}
- **Confidence**: {top_target['confidence']}
- **Location**: `{top_target['location']}`
"""
    else:
        md += "*No score data available*\n"
    
    md += """
---

## 📈 Trends (Last 3 Days)

### Protocol Type Distribution

"""
    
    trends = summary_data.get("trends", {})
    protocols = trends.get("last_3_days_protocols", {})
    if protocols:
        for protocol, count in protocols.items():
            md += f"- {protocol}: {count}\n"
    else:
        md += "*No data*\n"
    
    md += "\n### Most False Positive Checks\n\n"
    fp_checks = trends.get("last_3_days_false_positives", {})
    if fp_checks:
        for check, count in fp_checks.items():
            md += f"- {check}: {count}\n"
    else:
        md += "*No false positives recorded*\n"
    
    md += """
---

## 💡 Insights

### Value Indicators

- **Processing Rate**: Targets moved from ready → reviewed
- **Quality Signal**: False positive rate (lower is better)
- **Noise Reduction**: Deprioritized findings using registry
- **Failure Rate**: Scan/pipeline failures to investigate

### Tomorrow's Focus

1. Review failed targets and retry if needed
2. Check false_positive patterns for accuracy
3. Prioritize high-score findings for manual review

---

*Generated by Kimi Claw Bounty Hunter*
"""
    
    return md


def main():
    """主函数"""
    args = parse_args()
    
    date_str = get_date_str(args.date)
    print(f"📊 Generating Daily Summary for {date_str}")
    print("=" * 60)
    
    # 确保输出目录存在
    Path(args.output_dir).mkdir(parents=True, exist_ok=True)
    
    # 收集数据
    print("\n🔍 Analyzing data sources...")
    
    print("   📋 Target queues...")
    target_stats = analyze_target_queue(date_str)
    
    print("   📁 Case files...")
    case_stats = analyze_cases(date_str)
    
    print("   🎯 Triage outputs...")
    triage_stats = analyze_triage(date_str)
    
    print("   📚 Noise registry...")
    noise_stats = analyze_noise_registry()
    
    print("   📊 Score stats...")
    score_stats = analyze_score_stats(date_str)
    
    print("   📈 Last 3 days protocols...")
    last_3d_protocols = analyze_last_3_days_protocols(date_str)
    
    print("   📉 Last 3 days false positives...")
    last_3d_fp = analyze_last_3_days_false_positives(date_str)
    
    # 构建摘要
    summary_data = {
        "date": date_str,
        "generated_at": datetime.now().isoformat(),
        "target_stats": target_stats or {},
        "case_stats": case_stats or {},
        "triage_stats": triage_stats or {},
        "noise_stats": noise_stats or {},
        "score_stats": score_stats or {},
        "trends": {
            "last_3_days_protocols": last_3d_protocols,
            "last_3_days_false_positives": last_3d_fp
        }
    }
    
    # 保存 JSON
    json_path = os.path.join(args.output_dir, f"daily_summary_{date_str}.json")
    with open(json_path, "w") as f:
        json.dump(summary_data, f, indent=2)
    print(f"\n💾 JSON saved: {json_path}")
    
    # 生成并保存 Markdown
    md_content = generate_markdown_summary(summary_data, date_str)
    md_path = os.path.join(args.output_dir, f"daily_summary_{date_str}.md")
    with open(md_path, "w") as f:
        f.write(md_content)
    print(f"💾 Markdown saved: {md_path}")
    
    # 打印简要摘要
    print("\n" + "=" * 60)
    print("📈 Quick Summary")
    print("=" * 60)
    
    if target_stats:
        print(f"   Targets: {target_stats.get('total_targets', 0)}")
        for status, count in target_stats.get("status_breakdown", {}).items():
            print(f"      - {status}: {count}")
    
    if case_stats:
        print(f"\n   Cases: {case_stats.get('total_new_cases', 0)}")
        print(f"      - False positives: {case_stats.get('false_positive_count', 0)}")
    
    if triage_stats:
        print(f"\n   Deprioritized: {triage_stats.get('deprioritized_count', 0)}")
    
    if score_stats:
        print(f"\n   Score Stats:")
        print(f"      - Avg top score: {score_stats.get('avg_top_score', 0):.0f}")
        print(f"      - Highest: {score_stats.get('max_score', 0)}")
        if score_stats.get('highest_score_target'):
            print(f"      - Top target: {score_stats['highest_score_target']['project']}")
    
    if last_3d_protocols:
        print(f"\n   Top Protocol (3d): {list(last_3d_protocols.keys())[0] if last_3d_protocols else 'N/A'}")
    
    print("\n📌 View full report:")
    print(f"   cat {md_path}")
    print(f"\n   Or use: python3 scripts/show_daily_summary.py --date {date_str}")
    
    return 0


if __name__ == "__main__":
    exit(main())
