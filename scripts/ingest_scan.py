#!/usr/bin/env python3
"""
ingest_scan.py
从本地扫描结果 JSON 读取内容，归一化为统一 finding 结构。

保存到 data/scans/
"""

import argparse
import json
import os
from datetime import datetime
from pathlib import Path


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Ingest scanner output")
    parser.add_argument("--input", "-i", required=True, help="Scanner output JSON file")
    parser.add_argument("--scanner", "-s", default="slither", help="Scanner name (slither/mythril/4naly3er)")
    parser.add_argument("--project", "-p", required=True, help="Project name")
    return parser.parse_args()


def load_scanner_config(config_path="configs/scanner.json"):
    """加载扫描器配置"""
    if not os.path.exists(config_path):
        return {}
    
    with open(config_path, "r") as f:
        return json.load(f)


def parse_slither_output(data):
    """解析 Slither 输出"""
    findings = []
    
    for result in data.get("results", []):
        finding = {
            "scanner": "slither",
            "check": result.get("check"),
            "title": result.get("description", "").split("\n")[0][:100],
            "description": result.get("description", ""),
            "file": result.get("filename", ""),
            "line": result.get("lines", [0])[0] if result.get("lines") else 0,
            "severity": result.get("impact", "informational"),
            "confidence": "observation",  # 默认保守
            "raw": result
        }
        findings.append(finding)
    
    return findings


def normalize_findings(input_path, scanner_name):
    """归一化 finding 结构"""
    with open(input_path, "r") as f:
        data = json.load(f)
    
    if scanner_name == "slither":
        return parse_slither_output(data)
    else:
        # 其他扫描器的解析器预留
        print(f"⚠️  Parser for {scanner_name} not implemented yet")
        return []


def save_normalized(findings, project_name, output_dir="data/scans"):
    """保存归一化结果"""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    filename = f"{project_name}_scan_{datetime.now().strftime('%Y%m%d')}.json"
    output_path = os.path.join(output_dir, filename)
    
    output_data = {
        "project": project_name,
        "generated_at": datetime.now().isoformat(),
        "total_findings": len(findings),
        "findings": findings
    }
    
    with open(output_path, "w") as f:
        json.dump(output_data, f, indent=2)
    
    return output_path


def main():
    """主函数"""
    args = parse_args()
    
    print("📥 Ingest Scan Results")
    print("-" * 40)
    
    # 1. 检查输入文件
    if not os.path.exists(args.input):
        print(f"❌ Input file not found: {args.input}")
        return 1
    
    print(f"📄 Input: {args.input}")
    print(f"🔧 Scanner: {args.scanner}")
    print(f"📁 Project: {args.project}")
    
    # 2. 解析并归一化
    try:
        findings = normalize_findings(args.input, args.scanner)
        print(f"✅ Parsed {len(findings)} findings")
    except Exception as e:
        print(f"❌ Parse error: {e}")
        return 1
    
    # 3. 保存
    output_path = save_normalized(findings, args.project)
    print(f"💾 Saved to: {output_path}")
    
    # 4. 摘要
    if findings:
        print("-" * 40)
        print("Finding types:")
        from collections import Counter
        checks = Counter(f["check"] for f in findings)
        for check, count in checks.most_common(5):
            print(f"  • {check}: {count}")
    
    print(f"\n📌 Next step: Run triage_findings.py")
    return 0


if __name__ == "__main__":
    exit(main())
