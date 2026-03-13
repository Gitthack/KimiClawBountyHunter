#!/usr/bin/env python3
"""
triage_findings.py
读取统一 finding 数据，去重、按优先级排序，生成 cases。

新增功能：
- 为每条 finding 分配唯一 case_id
- 输出到 data/cases/{project}_cases_*.json
- 参考 noise_registry 对历史 false_positive 降权（不删除）

优先级：needs_review > candidate > observation
去重：同文件同标题只保留一条
输出：triaged findings + cases 文件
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
    parser.add_argument("--no-deprioritize", action="store_true", help="Disable noise-based deprioritization")
    return parser.parse_args()


def generate_case_id(project, finding, index):
    """生成唯一 case_id"""
    # 格式: CASE-{project}-{date}-{index}-{short_hash}
    date_str = datetime.now().strftime("%Y%m%d")
    
    # 使用 finding 内容生成短 hash（用于区分不同 finding）
    content = f"{finding.get('file', '')}:{finding.get('line', 0)}:{finding.get('title', '')}"
    short_hash = hex(hash(content) % 10000)[2:].zfill(4)
    
    case_id = f"CASE-{project.upper()}-{date_str}-{index:03d}-{short_hash}"
    return case_id


def load_scoring_rules(rules_path="configs/scoring_rules.json"):
    """加载 Protocol-Aware Scoring 规则"""
    if not os.path.exists(rules_path):
        # 返回默认权重
        return {
            "protocol_weights": {"default": 1.0},
            "check_weights": {"default": 1.0},
            "file_path_weights": {"default": 1.0}
        }
    
    try:
        with open(rules_path, "r") as f:
            return json.load(f)
    except:
        return {
            "protocol_weights": {"default": 1.0},
            "check_weights": {"default": 1.0},
            "file_path_weights": {"default": 1.0}
        }


def load_noise_registry(noise_path="data/cases/noise_registry.json"):
    """加载噪音登记簿"""
    if not os.path.exists(noise_path):
        return {}
    
    try:
        with open(noise_path, "r") as f:
            data = json.load(f)
        
        # 构建查找字典
        noise_map = {}
        for entry in data.get("entries", []):
            key = f"{entry.get('project')}:{entry.get('file')}:{entry.get('title')}"
            noise_map[key] = entry
            
            # 也支持模糊匹配（只匹配文件和 check）
            fuzzy_key = f"{entry.get('project')}:{entry.get('file')}:{entry.get('check')}"
            if fuzzy_key not in noise_map:
                noise_map[fuzzy_key] = entry
        
        return noise_map
    except:
        return {}


def detect_protocol_type(project_name, findings):
    """根据项目名称和 findings 检测协议类型"""
    name_lower = project_name.lower()
    
    # 从项目名称推断
    if any(x in name_lower for x in ["openzeppelin", "solmate", "prb-math", "oz"]):
        return "library"
    if any(x in name_lower for x in ["aave", "compound", "morpho", "liquity"]):
        return "lending"
    if any(x in name_lower for x in ["uniswap", "sushiswap", "pancake", "curve", "balancer"]):
        return "dex"
    if any(x in name_lower for x in ["wormhole", "layerzero", "axelar", "multichain", "hop"]):
        return "bridge"
    if any(x in name_lower for x in ["yearn", "convex", "beefy", "harvest", "alpaca"]):
        return "vault"
    if any(x in name_lower for x in ["snapshot", "tally", "governor"]):
        return "governance"
    if any(x in name_lower for x in ["chainlink", "pyth", "band"]):
        return "oracle"
    if any(x in name_lower for x in ["stargate", "lido", "rocketpool", "eigenlayer"]):
        return "staking"
    
    # 从文件路径推断
    if findings:
        for f in findings[:10]:  # 检查前10个 finding
            file_path = f.get("file", "").lower()
            if any(x in file_path for x in ["vault", "strategy"]):
                return "vault"
            if any(x in file_path for x in ["pool", "amm", "swap", "router"]):
                return "dex"
            if any(x in file_path for x in ["bridge", "gateway", "crosschain"]):
                return "bridge"
            if any(x in file_path for x in ["lending", "borrow", "loan"]):
                return "lending"
            if any(x in file_path for x in ["oracle", "price"]):
                return "oracle"
    
    return "default"


def compute_protocol_weight(protocol_type, scoring_rules):
    """计算协议类型权重"""
    weights = scoring_rules.get("protocol_weights", {})
    return weights.get(protocol_type, weights.get("default", 1.0))


def compute_check_weight(check_name, scoring_rules):
    """计算 Slither check 权重"""
    weights = scoring_rules.get("check_weights", {})
    check_lower = check_name.lower()
    
    # 精确匹配
    if check_lower in weights:
        return weights[check_lower]
    
    # 前缀匹配
    for key, weight in weights.items():
        if key in check_lower or check_lower in key:
            return weight
    
    return weights.get("default", 1.0)


def compute_file_weight(file_path, scoring_rules):
    """计算文件路径权重"""
    weights = scoring_rules.get("file_path_weights", {})
    path_lower = file_path.lower()
    
    for keyword, weight in weights.items():
        if keyword in path_lower:
            return weight
    
    return weights.get("default", 1.0)
    """加载噪音登记簿"""
    if not os.path.exists(noise_path):
        return {}
    
    try:
        with open(noise_path, "r") as f:
            data = json.load(f)
        
        # 构建查找字典
        noise_map = {}
        for entry in data.get("entries", []):
            key = f"{entry.get('project')}:{entry.get('file')}:{entry.get('title')}"
            noise_map[key] = entry
            
            # 也支持模糊匹配（只匹配文件和 check）
            fuzzy_key = f"{entry.get('project')}:{entry.get('file')}:{entry.get('check')}"
            if fuzzy_key not in noise_map:
                noise_map[fuzzy_key] = entry
        
        return noise_map
    except:
        return {}


def is_known_noise(finding, project, noise_registry):
    """检查是否是已知的 false_positive - 支持宽松匹配"""
    if not noise_registry:
        return False, None
    
    finding_file = finding.get('file', '')
    finding_title = finding.get('title', '')
    finding_check = finding.get('check', '')
    
    for key, entry in noise_registry.items():
        entry_project = entry.get('project', '')
        entry_file = entry.get('file', '')
        entry_title = entry.get('title', '')
        entry_check = entry.get('check', '')
        
        # 项目必须匹配
        if entry_project != project:
            continue
        
        # 文件路径匹配（部分匹配即可）
        file_match = (entry_file in finding_file) or (finding_file in entry_file)
        
        # 标题匹配（部分匹配即可）
        title_match = (entry_title in finding_title) or (finding_title in entry_title)
        
        # check 类型匹配
        check_match = entry_check == finding_check
        
        # 如果文件和check都匹配，认为是已知noise
        if file_match and check_match:
            return True, entry
        
        # 如果标题完全匹配，也认为是已知noise
        if title_match and file_match:
            return True, entry
    
    return False, None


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
        key = f"{finding.get('file', '')}:{finding.get('title', '')}"
        
        if key not in seen:
            seen[key] = finding
        else:
            existing = seen[key]
            severity_order = {"high": 3, "medium": 2, "low": 1, "informational": 0}
            
            new_sev = severity_order.get(finding.get("severity", "").lower(), 0)
            old_sev = severity_order.get(existing.get("severity", "").lower(), 0)
            
            if new_sev > old_sev:
                seen[key] = finding
                print(f"    ↻ Replaced with higher severity: {key[:60]}...")
    
    return list(seen.values())


def determine_confidence(finding, deprioritize_info=None):
    """确定置信度 - 严格版"""
    # 如果是已知的 false positive，直接返回 known_noise
    if deprioritize_info:
        return "known_noise"
    
    check = finding.get("check", "").lower()
    file_path = finding.get("file", "").lower()
    severity = finding.get("severity", "").lower()
    
    skip_patterns = ["test", "script", "mock", "utils", "lib/", "node_modules"]
    for pattern in skip_patterns:
        if pattern in file_path:
            return "observation"
    
    needs_review_checks = [
        "reentrancy", "access-control", "unchecked-transfer",
        "missing-access", "tx-origin"
    ]
    
    for nr in needs_review_checks:
        if nr in check and severity in ["high", "critical"]:
            return "needs_review"
    
    candidate_checks = [
        "arithmetic", "delegatecall", "assembly", "encode-packed",
        "unchecked-lowlevel", "unchecked-send"
    ]
    
    for c in candidate_checks:
        if c in check and severity in ["medium", "high"]:
            return "candidate"
    
    return "observation"


def score_finding(finding, project, noise_registry, scoring_rules, protocol_type, deprioritize=True):
    """为 finding 打分 - 支持 Protocol-Aware Scoring"""
    deprioritize_info = None
    score_breakdown = {}
    finding_is_known_noise = False
    
    # 1. 基础分数（base_score）
    base_score = 0
    
    # 检查是否是已知噪音
    if deprioritize and noise_registry:
        is_noise_result, noise_entry = is_known_noise(finding, project, noise_registry)
        if is_noise_result:
            finding_is_known_noise = True
            base_score -= 500
            deprioritize_info = {
                "reason": "Known false positive from noise registry",
                "first_marked": noise_entry.get("first_marked_at"),
                "count": noise_entry.get("count", 1)
            }
    
    # 置信度权重
    confidence_scores = {
        "needs_review": 1000,
        "candidate": 100,
        "observation": 0,
        "known_noise": 0
    }
    
    # 如果是 known noise，直接设为 observation，不加分
    if is_known_noise:
        confidence = "observation"
    else:
        confidence = determine_confidence(finding)
    
    base_score += confidence_scores.get(confidence, 0)
    
    # severity 权重
    severity_scores = {
        "high": 50,
        "medium": 20,
        "low": 5,
        "informational": 0
    }
    base_score += severity_scores.get(finding.get("severity", "").lower(), 0)
    
    # 涉及资金的 bonus
    money_keywords = ["transfer", "withdraw", "mint", "burn", "send", "call{value}"]
    title_and_desc = f"{finding.get('title', '')} {finding.get('description', '')}".lower()
    for kw in money_keywords:
        if kw in title_and_desc:
            base_score += 30
            break
    
    score_breakdown["base_score"] = base_score
    
    # 2. Protocol weight
    protocol_weight = compute_protocol_weight(protocol_type, scoring_rules)
    score_breakdown["protocol_weight"] = protocol_weight
    score_breakdown["protocol_type"] = protocol_type
    
    # 3. Check weight
    check_name = finding.get("check", "")
    check_weight = compute_check_weight(check_name, scoring_rules)
    score_breakdown["check_weight"] = check_weight
    
    # 4. File path weight
    file_path = finding.get("file", "")
    file_weight = compute_file_weight(file_path, scoring_rules)
    score_breakdown["file_weight"] = file_weight
    
    # 5. 最终分数计算
    final_score = int(base_score * protocol_weight * check_weight * file_weight)
    score_breakdown["final_score"] = final_score
    
    return final_score, deprioritize_info, score_breakdown, finding_is_known_noise


def filter_noise(findings):
    """过滤噪音 - 按 USER.md 的低噪音规则"""
    filtered = []
    
    for finding in findings:
        check = finding.get("check", "").lower()
        severity = finding.get("severity", "").lower()
        file_path = finding.get("file", "").lower()
        
        if severity == "informational":
            continue
        
        noise_checks = ["dead-code", "naming-convention", "unused", "solhint"]
        if any(nc in check for nc in noise_checks):
            continue
        
        if any(x in file_path for x in ["/test/", "/script/", "/tests/", ".t.sol"]):
            continue
        
        if any(x in file_path for x in ["/lib/", "node_modules", "@openzeppelin"]):
            continue
        
        filtered.append(finding)
    
    return filtered


def generate_case(finding, project, rank, score, score_breakdown, deprioritize_info=None, is_known_noise=False):
    """生成 case 条目"""
    
    # 如果是 known noise，强制降级 confidence
    if is_known_noise:
        confidence = "observation"
        status = "known_noise"
    else:
        confidence = determine_confidence(finding)
        status = "open"
    
    case_id = generate_case_id(project, finding, rank)
    
    next_steps = {
        "needs_review": "优先复查（明显可疑）",
        "candidate": "人工验证（可能有问题）",
        "observation": "低优先级监控"
    }
    
    quick_judges = {
        "needs_review": "YES（明显有问题）",
        "candidate": "CHECK（需要验证）",
        "observation": "NO（可能是设计）"
    }
    
    case = {
        "case_id": case_id,
        "project": project,
        "rank": rank,
        "title": finding.get("title", "Untitled"),
        "location": f"{finding.get('file', 'unknown')}:{finding.get('line', 0)}",
        "file": finding.get("file", "unknown"),
        "line": finding.get("line", 0),
        "check": finding.get("check", "unknown"),
        "reason": finding.get("description", "")[:150] + "..." if len(finding.get("description", "")) > 150 else finding.get("description", ""),
        "next_step": next_steps.get(confidence, "人工复查"),
        "quick_judge": quick_judges.get(confidence, "CHECK"),
        "confidence": confidence,
        "severity": finding.get("severity", "unknown"),
        "status": status,  # 使用 status 变量
        "score": score,
        "score_breakdown": score_breakdown,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "notes": "",
        "raw_finding": finding
    }
    
    if deprioritize_info:
        case["deprioritized"] = True
        case["deprioritize_reason"] = deprioritize_info
    
    return case


def save_triage(triage_items, project_name, all_count, filtered_count, output_dir="data/triage"):
    """保存 triage 结果"""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    filename = f"{project_name}_triage_{datetime.now().strftime('%Y%m%d')}.json"
    output_path = os.path.join(output_dir, filename)
    
    needs_review = [i for i in triage_items if i["confidence"] == "needs_review"]
    candidates = [i for i in triage_items if i["confidence"] == "candidate"]
    observations = [i for i in triage_items if i["confidence"] == "observation"]
    known_noise = [i for i in triage_items if i.get("status") == "known_noise"]
    
    output_data = {
        "project": project_name,
        "generated_at": datetime.now().isoformat(),
        "stats": {
            "total_raw": all_count,
            "after_noise_filter": filtered_count,
            "needs_review": len(needs_review),
            "candidate": len(candidates),
            "observation": len(observations),
            "known_noise": len(known_noise),
            "output_top": len(triage_items)
        },
        "triage_items": triage_items
    }
    
    with open(output_path, "w") as f:
        json.dump(output_data, f, indent=2)
    
    return output_path


def save_cases(cases, project_name, deprioritized_count=0, output_dir="data/cases"):
    """保存 cases 文件"""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    filename = f"{project_name}_cases_{datetime.now().strftime('%Y%m%d')}.json"
    output_path = os.path.join(output_dir, filename)
    
    output_data = {
        "project": project_name,
        "generated_at": datetime.now().isoformat(),
        "stats": {
            "total_cases": len(cases),
            "deprioritized": deprioritized_count,
            "known_noise": len([c for c in cases if c.get("status") == "known_noise"]),
            "open": len([c for c in cases if c.get("status") == "open"]),
            "false_positive": len([c for c in cases if c.get("status") == "false_positive"]),
            "needs_review": len([c for c in cases if c.get("status") == "needs_review"]),
            "monitoring": len([c for c in cases if c.get("status") == "monitoring"]),
            "closed": len([c for c in cases if c.get("status") == "closed"])
        },
        "cases": cases
    }
    
    with open(output_path, "w") as f:
        json.dump(output_data, f, indent=2)
    
    return output_path


def main():
    """主函数"""
    args = parse_args()
    
    print("🔍 Triage Findings (With Case Management)")
    print("=" * 60)
    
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
    
    # 3. 加载评分规则和协议类型检测
    print("\n📚 Loading scoring rules...")
    scoring_rules = load_scoring_rules()
    protocol_type = detect_protocol_type(args.project, all_findings)
    print(f"   Detected protocol type: {protocol_type}")
    print(f"   Protocol weight: {compute_protocol_weight(protocol_type, scoring_rules)}")
    
    # 4. 加载噪音登记簿
    noise_registry = {}
    if not args.no_deprioritize:
        print("\n📚 Loading noise registry...")
        noise_registry = load_noise_registry()
        if noise_registry:
            print(f"   Loaded {len(noise_registry)} known noise patterns")
        else:
            print("   No noise registry found (will create on first false_positive)")
    
    # 5. 过滤噪音
    print("\n🧹 Filtering noise...")
    filtered = filter_noise(all_findings)
    print(f"   After noise filter: {len(filtered)} (dropped {len(all_findings) - len(filtered)})")
    
    # 6. 去重
    print("\n🔍 Deduplicating...")
    deduped = deduplicate_findings(filtered)
    print(f"   After dedup: {len(deduped)} (removed {len(filtered) - len(deduped)} duplicates)")
    
    # 7. Protocol-Aware 打分排序
    print("\n📊 Scoring and ranking (Protocol-Aware)...")
    print(f"   Protocol: {protocol_type} (weight: {compute_protocol_weight(protocol_type, scoring_rules)})")
    if noise_registry:
        print("   (Known false positives will be deprioritized)")
    
    scored = []
    for finding in deduped:
        score, dep_info, score_breakdown, finding_is_known_noise = score_finding(
            finding, args.project, noise_registry, scoring_rules, protocol_type, not args.no_deprioritize
        )
        confidence = determine_confidence(finding)
        scored.append((finding, score, confidence, dep_info, score_breakdown, finding_is_known_noise))
    
    scored.sort(key=lambda x: (x[1], x[2]), reverse=True)
    
    # 8. 选择前 N 条并生成 cases
    print("\n" + "=" * 60)
    print(f"🎯 TOP {args.top} FINDINGS & CASES")
    print("=" * 60)
    
    cases = []
    triage_items = []
    deprioritized_count = 0
    
    for rank, (finding, score, confidence, dep_info, score_breakdown, finding_is_known_noise) in enumerate(scored[:args.top], 1):
        # 生成 case
        case = generate_case(finding, args.project, rank, score, score_breakdown, dep_info, finding_is_known_noise)
        cases.append(case)
        
        # 同时生成 triage item（包含 score_breakdown）
        triage_item = {
            "case_id": case["case_id"],
            "rank": rank,
            "title": case["title"],
            "location": case["location"],
            "confidence": case["confidence"],
            "severity": case["severity"],
            "quick_judge": case["quick_judge"],
            "score": score,
            "score_breakdown": score_breakdown,
            "status": case["status"],
            "deprioritized": case.get("deprioritized", False)
        }
        triage_items.append(triage_item)
        
        emoji = "🔴" if confidence == "needs_review" else "🟡" if confidence == "candidate" else "⚪"
        
        print(f"\n{rank}. {emoji} [{confidence.upper()}] Score: {score}")
        print(f"   🆔 Case ID: {case['case_id']}")
        print(f"   📍 {case['title'][:60]}...")
        print(f"   🔢 Base: {score_breakdown['base_score']} × Proto: {score_breakdown['protocol_weight']} × Check: {score_breakdown['check_weight']} × File: {score_breakdown['file_weight']}")
        print(f"   👉 Quick judge: {case['quick_judge']}")
        
        if dep_info:
            print(f"   ⚠️  DEPRIORITIZED: {dep_info['reason']}")
            deprioritized_count += 1
    
    # 8. 保存 triage 结果
    triage_path = save_triage(triage_items, args.project, len(all_findings), len(deduped))
    print(f"\n💾 Triage saved: {triage_path}")
    
    # 9. 保存 cases
    cases_path = save_cases(cases, args.project, deprioritized_count)
    print(f"💾 Cases saved: {cases_path}")
    
    # 10. 统计摘要
    print("\n" + "=" * 60)
    print("📈 Triage Summary")
    print("=" * 60)
    print(f"   Raw findings: {len(all_findings)}")
    print(f"   After filter: {len(deduped)}")
    print(f"   🔴 needs_review: {len([c for c in cases if c['confidence'] == 'needs_review'])}")
    print(f"   🟡 candidate: {len([c for c in cases if c['confidence'] == 'candidate'])}")
    print(f"   ⚪ observation: {len([c for c in cases if c['confidence'] == 'observation'])}")
    print(f"   📉 known_noise: {len([c for c in cases if c['status'] == 'known_noise'])}")
    if deprioritized_count > 0:
        print(f"   📉 Deprioritized (known noise): {deprioritized_count}")
    
    print(f"\n📌 Next steps:")
    print(f"   1. Alert:    python3 scripts/format_alert.py --project {args.project}")
    print(f"   2. Review:   Check cases in {cases_path}")
    print(f"   3. Update:   python3 scripts/update_case.py --project {args.project} --case-id CASE-XXX --status false_positive")
    
    return 0


if __name__ == "__main__":
    exit(main())
