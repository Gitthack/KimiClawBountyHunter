#!/usr/bin/env python3
"""
ingest_scan.py
从本地扫描结果 JSON 读取内容，归一化为统一 finding 结构。

保存到 data/scans/

支持 --test 模式使用内置样本数据，无需真实扫描结果。
"""

import argparse
import json
import os
from datetime import datetime
from pathlib import Path


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Ingest scanner output")
    parser.add_argument("--input", "-i", help="Scanner output JSON file (optional if --test)")
    parser.add_argument("--scanner", "-s", default="slither", help="Scanner name (slither/mythril/4naly3er)")
    parser.add_argument("--project", "-p", required=True, help="Project name")
    parser.add_argument("--test", action="store_true", help="Use built-in test sample, ignore --input")
    return parser.parse_args()


def get_test_sample():
    """内置测试样本数据，模拟 Slither 输出"""
    return {
        "results": [
            {
                "check": "reentrancy-eth",
                "description": "Reentrancy in Vault.withdraw() (contracts/Vault.sol#45-52):\nExternal call to msg.sender with value before state update.\nNo ReentrancyGuard modifier found.",
                "filename": "contracts/Vault.sol",
                "lines": [45, 52],
                "impact": "High",
                "confidence": "High"
            },
            {
                "check": "access-control",
                "description": "Missing access control on Bridge.mint() (contracts/Bridge.sol#128):\nFunction can be called by any address. No onlyOwner or role check found.",
                "filename": "contracts/Bridge.sol",
                "lines": [128],
                "impact": "High",
                "confidence": "High"
            },
            {
                "check": "unchecked-transfer",
                "description": "Unchecked transfer return value (contracts/Token.sol#89):\ntoken.transfer() return value not checked. Use SafeERC20 or check return value.",
                "filename": "contracts/Token.sol",
                "lines": [89],
                "impact": "Medium",
                "confidence": "Medium"
            },
            {
                "check": "unused-return",
                "description": "Unused return value (contracts/Utils.sol#12):\nlow-level call return value not checked.",
                "filename": "contracts/Utils.sol",
                "lines": [12],
                "impact": "Informational",
                "confidence": "Medium"
            },
            {
                "check": "reentrancy-eth",
                "description": "Reentrancy in Lending.borrow() (contracts/Lending.sol#234-240):\nExternal call before state update.",
                "filename": "contracts/Lending.sol",
                "lines": [234, 240],
                "impact": "High",
                "confidence": "High"
            },
            {
                "check": "dead-code",
                "description": "Dead code found (contracts/Old.sol#15):\nFunction _legacyMethod() is never called.",
                "filename": "contracts/Old.sol",
                "lines": [15],
                "impact": "Informational",
                "confidence": "High"
            }
        ]
    }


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


def normalize_findings(input_path, scanner_name, test_mode=False):
    """归一化 finding 结构"""
    if test_mode:
        data = get_test_sample()
        print(f"🧪 TEST MODE: Using built-in sample data")
    else:
        with open(input_path, "r") as f:
            data = json.load(f)
    
    if scanner_name == "slither":
        return parse_slither_output(data)
    else:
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
    
    # 1. 检查输入文件（如果不是 test 模式）
    if not args.test:
        if not args.input:
            print("❌ --input required (or use --test for sample data)")
            return 1
        if not os.path.exists(args.input):
            print(f"❌ Input file not found: {args.input}")
            print(f"   Use --test to run with sample data")
            return 1
        print(f"📄 Input: {args.input}")
    
    print(f"🔧 Scanner: {args.scanner}")
    print(f"📁 Project: {args.project}")
    
    # 2. 解析并归一化
    try:
        findings = normalize_findings(args.input, args.scanner, test_mode=args.test)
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
        
        # Severity breakdown
        print("\nSeverity breakdown:")
        severities = Counter(f["severity"] for f in findings)
        for sev, count in severities.most_common():
            print(f"  • {sev}: {count}")
    
    print(f"\n📌 Next step: Run triage_findings.py --project {args.project}")
    return 0


if __name__ == "__main__":
    exit(main())
