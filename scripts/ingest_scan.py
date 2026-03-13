#!/usr/bin/env python3
"""
ingest_scan.py
从本地扫描结果 JSON 读取内容，归一化为统一 finding 结构。

支持：
- --test 模式使用内置样本数据
- --input 指定任意 JSON 文件（手动导入）
- 格式校验，不匹配时给出清晰报错
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Ingest scanner output")
    parser.add_argument("--input", "-i", help="Scanner output JSON file path")
    parser.add_argument("--scanner", "-s", default="slither", help="Scanner name (slither/mythril/4naly3er/custom)")
    parser.add_argument("--project", "-p", required=True, help="Project name")
    parser.add_argument("--test", action="store_true", help="Use built-in test sample")
    return parser.parse_args()


def get_test_sample():
    """内置测试样本数据"""
    return {
        "results": [
            {
                "check": "reentrancy-eth",
                "description": "Reentrancy in Vault.withdraw() (contracts/Vault.sol#45-52):\nExternal call to msg.sender with value before state update.",
                "filename": "contracts/Vault.sol",
                "lines": [45, 52],
                "impact": "High",
                "confidence": "High"
            },
            {
                "check": "access-control",
                "description": "Missing access control on Bridge.mint() (contracts/Bridge.sol#128):\nFunction can be called by any address.",
                "filename": "contracts/Bridge.sol",
                "lines": [128],
                "impact": "High",
                "confidence": "High"
            },
            {
                "check": "unchecked-transfer",
                "description": "Unchecked transfer return value (contracts/Token.sol#89)",
                "filename": "contracts/Token.sol",
                "lines": [89],
                "impact": "Medium",
                "confidence": "Medium"
            }
        ]
    }


def validate_input_file(filepath):
    """验证输入文件是否存在且可读"""
    if not os.path.exists(filepath):
        return False, f"File not found: {filepath}"
    
    if not os.path.isfile(filepath):
        return False, f"Not a file: {filepath}"
    
    # 检查文件大小（防止加载过大的文件）
    size = os.path.getsize(filepath)
    max_size = 100 * 1024 * 1024  # 100MB
    if size > max_size:
        return False, f"File too large ({size / 1024 / 1024:.1f} MB), max 100MB"
    
    if size == 0:
        return False, "File is empty"
    
    return True, None


def find_scan_file(project_name, input_dir="data/incoming"):
    """查找 scan 文件，优先使用 truncated 版本"""
    # 优先尝试 truncated 版本（通常更小）
    truncated_file = os.path.join(input_dir, f"{project_name}_slither_truncated.json")
    if os.path.exists(truncated_file):
        return truncated_file
    
    # 回退到完整版本
    full_file = os.path.join(input_dir, f"{project_name}_slither.json")
    if os.path.exists(full_file):
        return full_file
    
    return None


def load_json_file(filepath):
    """加载 JSON 文件，失败时给出清晰报错"""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
    except UnicodeDecodeError:
        return None, "File encoding error (not UTF-8)"
    except Exception as e:
        return None, f"Cannot read file: {e}"
    
    try:
        data = json.loads(content)
        return data, None
    except json.JSONDecodeError as e:
        # 给出具体的 JSON 错误位置
        line_no = content[:e.pos].count('\n') + 1
        col_no = e.pos - content.rfind('\n', 0, e.pos)
        return None, f"Invalid JSON at line {line_no}, column {col_no}: {e.msg}"
    except Exception as e:
        return None, f"JSON parse error: {e}"


def detect_format(data):
    """自动检测 JSON 格式类型"""
    # Slither 格式 (真实输出: results.detectors)
    if "results" in data:
        if isinstance(data.get("results"), list):
            return "slither"
        if isinstance(data.get("results"), dict) and "detectors" in data["results"]:
            return "slither"
    
    # Mythril 格式
    if "issues" in data and isinstance(data.get("issues"), list):
        return "mythril"
    
    # 4naly3er 格式
    if "findings" in data and isinstance(data.get("findings"), list):
        return "4naly3er"
    
    # 已经是归一化格式
    if "project" in data and "findings" in data and isinstance(data.get("findings"), list):
        return "normalized"
    
    # 自定义格式（尝试推断）
    if isinstance(data, list):
        return "list"
    
    return "unknown"


def extract_location_from_slither(result):
    """
    从 Slither result 中提取文件路径和行号
    
    文件路径优先级：
    1. elements[0].source_mapping.filename_relative
    2. elements[0].source_mapping.filename_absolute
    3. elements[0].source_mapping.filename_short
    4. result["filename"]
    5. result["file"]
    
    行号优先级：
    1. source_mapping["lines"][0]
    2. source_mapping["starting_line"]
    3. result["line"]
    
    返回: (file, line)，如果全部缺失返回 ("unknown", 0)
    """
    filename = None
    line = None
    
    # 尝试从 elements[0].source_mapping 获取
    elements = result.get("elements", [])
    if elements and isinstance(elements, list) and len(elements) > 0:
        first_elem = elements[0]
        source_mapping = first_elem.get("source_mapping", {})
        
        if source_mapping:
            # 文件路径优先级
            filename = (source_mapping.get("filename_relative") or 
                       source_mapping.get("filename_absolute") or 
                       source_mapping.get("filename_short"))
            
            # 行号优先级
            lines = source_mapping.get("lines", [])
            if lines and isinstance(lines, list) and len(lines) > 0:
                line = lines[0]
            elif source_mapping.get("starting_line"):
                line = source_mapping["starting_line"]
    
    # 如果还没有文件名，尝试 result 顶层字段
    if not filename:
        filename = result.get("filename") or result.get("file")
    
    # 如果还没有行号，尝试 result 顶层字段
    if line is None:
        line = result.get("line")
    
    # 最终 fallback
    if not filename:
        filename = "unknown"
    if line is None:
        line = 0
    
    return filename, line


def parse_slither_output(data):
    """解析 Slither 输出 - 支持真实 Slither JSON 结构"""
    findings = []
    
    # 处理真实 Slither 格式 (results.detectors)
    results_data = data.get("results", {})
    if isinstance(results_data, dict) and "detectors" in results_data:
        results = results_data["detectors"]
    elif isinstance(results_data, list):
        results = results_data
    else:
        results = []
    
    print(f"   Found {len(results)} raw results from Slither")
    
    for result in results:
        # 提取核心字段
        check = result.get("check", "unknown")
        description = result.get("description", "")
        
        # 提取标题（第一行或前100字符）
        title = description.split("\n")[0][:100] if description else check
        
        # 使用新的位置提取函数
        filename, line = extract_location_from_slither(result)
        
        # 提取严重性
        impact = result.get("impact", "informational")
        severity = impact.lower()
        
        # 提取 Slither 置信度
        slither_confidence = result.get("confidence", "Medium")
        
        # 提取额外信息
        elements = result.get("elements", [])
        function_name = ""
        if elements and isinstance(elements, list):
            for elem in elements:
                if elem.get("type") == "function":
                    function_name = elem.get("name", "")
                    break
        
        finding = {
            "scanner": "slither",
            "check": check,
            "title": title,
            "description": description,
            "file": filename,
            "line": line,
            "severity": severity,
            "slither_confidence": slither_confidence,
            "function": function_name,
            "confidence": "observation",  # 我们的 triage 置信度，默认保守
            "raw": result
        }
        findings.append(finding)
    
    return findings


def parse_generic_list(data_list):
    """解析通用列表格式"""
    findings = []
    
    for i, item in enumerate(data_list):
        if not isinstance(item, dict):
            continue
        
        finding = {
            "scanner": "custom",
            "check": item.get("check", item.get("type", "unknown")),
            "title": item.get("title", item.get("description", f"Finding #{i}"))[:100],
            "description": item.get("description", item.get("message", "")),
            "file": item.get("file", item.get("filename", item.get("path", "unknown"))),
            "line": item.get("line", item.get("lines", 0)),
            "severity": item.get("severity", item.get("impact", "unknown")).lower(),
            "confidence": "observation",
            "raw": item
        }
        findings.append(finding)
    
    return findings


def normalize_findings(data, scanner_name, detected_format):
    """归一化 finding 结构"""
    
    if detected_format == "slither":
        return parse_slither_output(data)
    
    elif detected_format == "normalized":
        # 已经是归一化格式
        return data.get("findings", [])
    
    elif detected_format == "list":
        return parse_generic_list(data)
    
    elif detected_format == "unknown":
        # 尝试从任意格式提取
        print(f"⚠️  Unknown format, attempting generic extraction...")
        
        # 如果顶层是 dict，尝试找列表字段
        for key, value in data.items():
            if isinstance(value, list) and len(value) > 0 and isinstance(value[0], dict):
                print(f"   Found potential findings in field: {key}")
                return parse_generic_list(value)
        
        # 如果没有找到，报错
        raise ValueError(f"Cannot detect findings format. Expected fields: results, issues, findings, or a list")
    
    else:
        raise ValueError(f"Parser for {detected_format} not implemented")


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


def print_format_help():
    """打印格式帮助信息"""
    print("\n📖 Supported JSON Formats:")
    print("-" * 50)
    print("1. Slither format:")
    print('   {"results": [{"check": "...", "description": "...", ...}]}')
    print()
    print("2. Generic list:")
    print('   [{"title": "...", "file": "...", "line": 123, ...}]')
    print()
    print("3. Normalized format:")
    print('   {"project": "...", "findings": [...]}')
    print()
    print("Required fields per finding:")
    print("   - check/title/type (identifier)")
    print("   - file/path/filename (location)")
    print("   - line/lines (optional, number)")
    print("   - severity/impact (optional, string)")


def main():
    """主函数"""
    args = parse_args()
    
    print("📥 Ingest Scan Results")
    print("-" * 50)
    print(f"📁 Project: {args.project}")
    
    # 1. 确定数据源
    if args.test:
        print("🧪 TEST MODE: Using built-in sample data")
        data = get_test_sample()
        input_source = "test_sample"
        detected_format = "slither"
        
    elif args.input:
        print(f"📄 Input file: {args.input}")
        
        # 验证文件
        valid, error = validate_input_file(args.input)
        if not valid:
            print(f"❌ {error}")
            print()
            print("💡 Tip: Put your scan JSON in data/incoming/ and use:")
            print(f"   --input data/incoming/your_scan.json")
            return 1
        
        # 加载 JSON
        data, error = load_json_file(args.input)
        if data is None:
            print(f"❌ {error}")
            print_format_help()
            return 1
        
        input_source = args.input
        
        # 自动检测格式
        detected_format = detect_format(data)
        print(f"🔍 Detected format: {detected_format}")
        
    else:
        # 自动查找 scan 文件
        print("🔍 Auto-detecting scan file...")
        scan_file = find_scan_file(args.project)
        
        if not scan_file:
            print("❌ No scan file found")
            print()
            print("Expected files:")
            print(f"  data/incoming/{args.project}_slither_truncated.json")
            print(f"  data/incoming/{args.project}_slither.json")
            print()
            print("💡 To import a manual scan:")
            print("  1. Copy your scan JSON to data/incoming/my_scan.json")
            print("  2. Run: python3 scripts/ingest_scan.py --input data/incoming/my_scan.json --project my_project")
            return 1
        
        print(f"📄 Found: {scan_file}")
        
        # 验证文件
        valid, error = validate_input_file(scan_file)
        if not valid:
            print(f"❌ {error}")
            return 1
        
        # 加载 JSON
        data, error = load_json_file(scan_file)
        if data is None:
            print(f"❌ {error}")
            print_format_help()
            return 1
        
        input_source = scan_file
        
        # 自动检测格式
        detected_format = detect_format(data)
        print(f"🔍 Detected format: {detected_format}")
    
    # 2. 解析并归一化
    print(f"\n🔄 Normalizing findings...")
    try:
        findings = normalize_findings(data, args.scanner, detected_format)
        print(f"✅ Parsed {len(findings)} findings")
    except ValueError as e:
        print(f"❌ Format error: {e}")
        print_format_help()
        return 1
    except Exception as e:
        print(f"❌ Parse error: {e}")
        return 1
    
    if not findings:
        print("⚠️  No findings found in input")
        return 0
    
    # 3. 摘要
    print("\n📊 Finding summary:")
    from collections import Counter
    
    checks = Counter(f.get("check", "unknown") for f in findings)
    print("   By check:")
    for check, count in checks.most_common(5):
        print(f"      {check}: {count}")
    
    severities = Counter(f.get("severity", "unknown") for f in findings)
    print("   By severity:")
    for sev, count in severities.most_common():
        print(f"      {sev}: {count}")
    
    # 4. 保存
    output_path = save_normalized(findings, args.project)
    print(f"\n💾 Saved to: {output_path}")
    
    print(f"\n📌 Next step: Run triage_findings.py --project {args.project}")
    return 0


if __name__ == "__main__":
    exit(main())
