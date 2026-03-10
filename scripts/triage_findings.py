#!/usr/bin/env python3
"""
triage_findings.py
读取统一 finding 数据，选出前 3 条，按 prompts/triage.md 结构生成摘要。

输出到 data/triage/
"""

import argparse
import json
import os
from datetime import datetime
from pathlib import Path


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Triage scan findings")
    parser.add_argument("--project", "-p", required=True, help="Project name")
    parser.add_argument("--scan-file", "-s", help="Specific scan file (auto-detect if not set)")
    parser.add_argument("--top", "-n", type=int, default=3, help="Number of top findings to output")
    return parser.parse_args()


def find_scan_file(project_name, scans_dir="data/scans"):
    """自动查找项目的扫描结果文件"""
    pattern = f"{project_name}_scan_"
    
    if not os.path.exists(scans_dir):
        return None
    
    files = [f for f in os.listdir(scans_dir) if f.startswith(pattern) and f.endswith(".json")]
    
    if not files:
        return None
    
    # 返回最新的
    files.sort(reverse=True)
    return os.path.join(scans_dir, files[0])


def load_findings(scan_path):
    """加载扫描结果"""
    with open(scan_path, "r") as f:
        data = json.load(f)
    return data.get("findings", [])


def score_finding(finding):
    """为 finding 打分，用于排序"""
    score = 0
    
    # 根据 severity 加分
    severity_scores = {
        "high": 100,
        "medium": 50,
        "low": 20,
        "informational": 5
    }
    score += severity_scores.get(finding.get("severity", "").lower(), 0)
    
    # 根据 check 类型加分
    interesting_checks = [
        "reentrancy", "access-control", "unchecked-transfer",
        "arithmetic", "delegatecall", "tx-origin"
    ]
    check = finding.get("check", "").lower()
    for interesting in interesting_checks:
        if interesting in check:
            score += 50
            break
    
    return score


def determine_confidence(finding):
    """确定置信度"""
    check = finding.get("check", "").lower()
    
    # needs_review: 明显的安全问题模式
    needs_review_checks = [
        "reentrancy", "access-control", "unchecked-transfer",
        "hardcoded-address", "tx-origin"
    ]
    
    for nr in needs_review_checks:
        if nr in check:
            return "needs_review"
    
    # candidate: 可能有问题
    candidate_checks = [
        "arithmetic", "delegatecall", "assembly", "encode-packed"
    ]
    
    for c in candidate_checks:
        if c in check:
            return "candidate"
    
    # 默认 observation
    return "observation"


def generate_triage_item(finding, rank):
    """生成 triage 条目"""
    confidence = determine_confidence(finding)
    
    # 根据置信度生成下一步建议
    next_steps = {
        "needs_review": "优先人工复查，确认是否为真实问题",
        "candidate": "人工复查代码逻辑，验证工具报告",
        "observation": "记录观察，低优先级监控"
    }
    
    return {
        "rank": rank,
        "title": finding.get("title", "Untitled"),
        "location": f"{finding.get('file', 'unknown')}:{finding.get('line', 0)}",
        "reason": finding.get("description", "")[:150] + "...",
        "next_step": next_steps.get(confidence, "人工复查"),
        "confidence": confidence,
        "severity": finding.get("severity", "unknown"),
        "check": finding.get("check", "unknown"),
        "raw_finding": finding
    }


def save_triage(triage_items, project_name, output_dir="data/triage"):
    """保存 triage 结果"""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    filename = f"{project_name}_triage_{datetime.now().strftime('%Y%m%d')}.json"
    output_path = os.path.join(output_dir, filename)
    
    output_data = {
        "project": project_name,
        "generated_at": datetime.now().isoformat(),
        "total_reviewed": len(triage_items),
        "triage_items": triage_items
    }
    
    with open(output_path, "w") as f:
        json.dump(output_data, f, indent=2)
    
    return output_path


def main():
    """主函数"""
    args = parse_args()
    
    print("🔍 Triage Findings")
    print("-" * 40)
    
    # 1. 查找扫描文件
    scan_file = args.scan_file or find_scan_file(args.project)
    if not scan_file or not os.path.exists(scan_file):
        print(f"❌ Scan file not found for project: {args.project}")
        return 1
    
    print(f"📄 Scan file: {scan_file}")
    
    # 2. 加载 findings
    findings = load_findings(scan_file)
    print(f"📊 Total findings: {len(findings)}")
    
    if not findings:
        print("⚠️  No findings to triage")
        return 0
    
    # 3. 打分排序
    scored = [(f, score_finding(f)) for f in findings]
    scored.sort(key=lambda x: x[1], reverse=True)
    
    # 4. 选择前 N 条
    top_findings = scored[:args.top]
    
    # 5. 生成 triage 条目
    triage_items = []
    for rank, (finding, score) in enumerate(top_findings, 1):
        item = generate_triage_item(finding, rank)
        triage_items.append(item)
        print(f"\n{rank}. [{item['confidence'].upper()}] {item['title'][:50]}")
        print(f"   Location: {item['location']}")
        print(f"   Score: {score}")
    
    # 6. 保存
    output_path = save_triage(triage_items, args.project)
    print(f"\n💾 Saved to: {output_path}")
    
    print("-" * 40)
    print("📌 Next step: Run format_alert.py and send_telegram.py")
    
    return 0


if __name__ == "__main__":
    exit(main())
