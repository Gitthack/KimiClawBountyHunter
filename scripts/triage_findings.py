#!/usr/bin/env python3
"""
triage_findings.py
读取统一 finding 数据，去重、按优先级排序，选出前 3 条最值得复查的线索。

优先级：needs_review > candidate > observation
去重：同文件同标题只保留一条
输出：仅前 3 条到 data/triage/
"""

import argparse
import json
import os
from datetime import datetime
from pathlib import Path
from collections import OrderedDict


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Triage scan findings")
    parser.add_argument("--project", "-p", required=True, help="Project name")
    parser.add_argument("--scan-file", "-s", help="Specific scan file (auto-detect if not set)")
    parser.add_argument("--top", "-n", type=int, default=3, help="Number of top findings to output (default: 3)")
    return parser.parse_args()


def find_scan_file(project_name, scans_dir="data/scans"):
    """自动查找项目的扫描结果文件"""
    pattern = f"{project_name}_scan_"
    
    if not os.path.exists(scans_dir):
        return None
    
    files = [f for f in os.listdir(scans_dir) if f.startswith(pattern) and f.endswith(".json")]
    
    if not files:
        return None
    
    files.sort(reverse=True)
    return os.path.join(scans_dir, files[0])


def load_findings(scan_path):
    """加载扫描结果"""
    with open(scan_path, "r") as f:
        data = json.load(f)
    return data.get("findings", [])


def deduplicate_findings(findings):
    """去重：同文件同标题只保留一条"""
    seen = OrderedDict()
    
    for finding in findings:
        # 创建唯一键：文件 + 标题
        key = f"{finding.get('file', '')}:{finding.get('title', '')}"
        
        if key not in seen:
            seen[key] = finding
        else:
            # 如果已存在，保留 severity 更高的
            existing = seen[key]
            severity_order = {"high": 3, "medium": 2, "low": 1, "informational": 0}
            
            new_sev = severity_order.get(finding.get("severity", "").lower(), 0)
            old_sev = severity_order.get(existing.get("severity", "").lower(), 0)
            
            if new_sev > old_sev:
                seen[key] = finding
                print(f"    ↻ Replaced with higher severity: {key[:60]}...")
    
    return list(seen.values())


def determine_confidence(finding):
    """确定置信度 - 严格版"""
    check = finding.get("check", "").lower()
    file_path = finding.get("file", "").lower()
    severity = finding.get("severity", "").lower()
    
    # 首先过滤掉非核心文件
    skip_patterns = ["test", "script", "mock", "utils", "lib/", "node_modules"]
    for pattern in skip_patterns:
        if pattern in file_path:
            return "observation"
    
    # needs_review: 明显的安全问题 + 涉及资金 + High severity
    needs_review_checks = [
        "reentrancy", "access-control", "unchecked-transfer",
        "missing-access", "tx-origin"
    ]
    
    for nr in needs_review_checks:
        if nr in check and severity in ["high", "critical"]:
            return "needs_review"
    
    # candidate: 可能有问题，但不是明显的资金风险
    candidate_checks = [
        "arithmetic", "delegatecall", "assembly", "encode-packed",
        "unchecked-lowlevel", "unchecked-send"
    ]
    
    for c in candidate_checks:
        if c in check and severity in ["medium", "high"]:
            return "candidate"
    
    # 默认 observation
    return "observation"


def score_finding(finding):
    """为 finding 打分，用于排序 - 优先按置信度，其次按严重性"""
    score = 0
    
    # 置信度权重（最高优先级）
    confidence_scores = {
        "needs_review": 1000,
        "candidate": 100,
        "observation": 0
    }
    score += confidence_scores.get(determine_confidence(finding), 0)
    
    # severity 权重
    severity_scores = {
        "high": 50,
        "medium": 20,
        "low": 5,
        "informational": 0
    }
    score += severity_scores.get(finding.get("severity", "").lower(), 0)
    
    # 涉及资金的 bonus
    money_keywords = ["transfer", "withdraw", "mint", "burn", "send", "call{value}"]
    title_and_desc = f"{finding.get('title', '')} {finding.get('description', '')}".lower()
    for kw in money_keywords:
        if kw in title_and_desc:
            score += 30
            break
    
    return score


def filter_noise(findings):
    """过滤噪音 - 按 USER.md 的低噪音规则"""
    filtered = []
    
    for finding in findings:
        check = finding.get("check", "").lower()
        severity = finding.get("severity", "").lower()
        file_path = finding.get("file", "").lower()
        
        # 丢弃 informational/optimization
        if severity == "informational":
            continue
        
        # 丢弃 dead code / naming / style 问题
        noise_checks = ["dead-code", "naming-convention", "unused", "solhint"]
        if any(nc in check for nc in noise_checks):
            continue
        
        # 丢弃 test/script 文件
        if any(x in file_path for x in ["/test/", "/script/", "/tests/", ".t.sol"]):
            continue
        
        # 丢弃依赖库
        if any(x in file_path for x in ["/lib/", "node_modules", "@openzeppelin"]):
            continue
        
        filtered.append(finding)
    
    return filtered


def generate_triage_item(finding, rank):
    """生成 triage 条目"""
    confidence = determine_confidence(finding)
    
    # 根据置信度生成下一步建议
    next_steps = {
        "needs_review": "优先复查（明显可疑）",
        "candidate": "人工验证（可能有问题）",
        "observation": "低优先级监控"
    }
    
    # 快速判断建议
    quick_judges = {
        "needs_review": "YES（明显有问题）",
        "candidate": "CHECK（需要验证）",
        "observation": "NO（可能是设计）"
    }
    
    return {
        "rank": rank,
        "title": finding.get("title", "Untitled"),
        "location": f"{finding.get('file', 'unknown')}:{finding.get('line', 0)}",
        "reason": finding.get("description", "")[:150] + "..." if len(finding.get("description", "")) > 150 else finding.get("description", ""),
        "next_step": next_steps.get(confidence, "人工复查"),
        "quick_judge": quick_judges.get(confidence, "CHECK"),
        "confidence": confidence,
        "severity": finding.get("severity", "unknown"),
        "check": finding.get("check", "unknown"),
        "score": score_finding(finding)
    }


def save_triage(triage_items, project_name, all_count, filtered_count, output_dir="data/triage"):
    """保存 triage 结果"""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    filename = f"{project_name}_triage_{datetime.now().strftime('%Y%m%d')}.json"
    output_path = os.path.join(output_dir, filename)
    
    # 分离不同置信度的项目
    needs_review = [i for i in triage_items if i["confidence"] == "needs_review"]
    candidates = [i for i in triage_items if i["confidence"] == "candidate"]
    observations = [i for i in triage_items if i["confidence"] == "observation"]
    
    output_data = {
        "project": project_name,
        "generated_at": datetime.now().isoformat(),
        "stats": {
            "total_raw": all_count,
            "after_noise_filter": filtered_count,
            "needs_review": len(needs_review),
            "candidate": len(candidates),
            "observation": len(observations),
            "output_top": len(triage_items)
        },
        "triage_items": triage_items
    }
    
    with open(output_path, "w") as f:
        json.dump(output_data, f, indent=2)
    
    return output_path


def main():
    """主函数"""
    args = parse_args()
    
    print("🔍 Triage Findings (Low Noise Mode)")
    print("-" * 50)
    
    # 1. 查找扫描文件
    scan_file = args.scan_file or find_scan_file(args.project)
    if not scan_file or not os.path.exists(scan_file):
        print(f"❌ Scan file not found for project: {args.project}")
        return 1
    
    print(f"📄 Scan file: {scan_file}")
    
    # 2. 加载 findings
    all_findings = load_findings(scan_file)
    print(f"📊 Total findings: {len(all_findings)}")
    
    if not all_findings:
        print("⚠️  No findings to triage")
        return 0
    
    # 3. 过滤噪音
    print("\n🧹 Filtering noise...")
    filtered = filter_noise(all_findings)
    print(f"   After noise filter: {len(filtered)} (dropped {len(all_findings) - len(filtered)})")
    
    # 4. 去重
    print("\n🔍 Deduplicating...")
    deduped = deduplicate_findings(filtered)
    print(f"   After dedup: {len(deduped)} (removed {len(filtered) - len(deduped)} duplicates)")
    
    # 5. 打分排序
    print("\n📊 Scoring and ranking...")
    scored = [(f, score_finding(f), determine_confidence(f)) for f in deduped]
    # 按分数降序，同分数按置信度排序
    scored.sort(key=lambda x: (x[1], x[2]), reverse=True)
    
    # 6. 选择前 N 条
    top_findings = scored[:args.top]
    
    # 7. 生成 triage 条目
    print("\n" + "-" * 50)
    print(f"🎯 TOP {len(top_findings)} FINDINGS")
    print("-" * 50)
    
    triage_items = []
    for rank, (finding, score, confidence) in enumerate(top_findings, 1):
        item = generate_triage_item(finding, rank)
        triage_items.append(item)
        
        emoji = "🔴" if item["confidence"] == "needs_review" else "🟡" if item["confidence"] == "candidate" else "⚪"
        print(f"\n{rank}. {emoji} [{item['confidence'].upper()}] Score: {score}")
        print(f"   {item['title'][:60]}...")
        print(f"   📍 {item['location']}")
        print(f"   👉 Quick judge: {item['quick_judge']}")
    
    # 8. 保存
    output_path = save_triage(triage_items, args.project, len(all_findings), len(deduped))
    print(f"\n💾 Saved to: {output_path}")
    
    # 9. 统计摘要
    print("\n" + "-" * 50)
    print("📈 Triage Summary")
    print("-" * 50)
    print(f"   Raw findings: {len(all_findings)}")
    print(f"   After filter: {len(deduped)}")
    print(f"   🔴 needs_review: {len([i for i in triage_items if i['confidence'] == 'needs_review'])}")
    print(f"   🟡 candidate: {len([i for i in triage_items if i['confidence'] == 'candidate'])}")
    print(f"   ⚪ observation: {len([i for i in triage_items if i['confidence'] == 'observation'])}")
    print(f"\n📌 Next step: Run format_alert.py --project {args.project}")
    
    return 0


if __name__ == "__main__":
    exit(main())
