#!/usr/bin/env python3
"""
verify_bounty_scope.py
Bounty 范围验证器 + 人工审核门

对 discover_bounties.py 发现的 repo 进行二次校验，确保目标是：
- 官方组织下的 repo
- 主协议实现，不是 starter/toolkit/demo
- 不是 fork/mirror
- 有 bounty/contest 明确关联

用法：
  python3 scripts/verify_bounty_scope.py --input data/incoming/bounty_repos_20260311.json
  python3 scripts/verify_bounty_scope.py --source github
"""

import argparse
import json
import os
import re
from datetime import datetime, timedelta
from pathlib import Path


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Verify bounty target scope and authenticity")
    parser.add_argument("--input", "-i", help="Input bounty repos JSON file")
    parser.add_argument("--source", "-s", choices=["github", "immunefi", "sherlock", "code4rena", "all"],
                        default="all", help="Filter by source")
    parser.add_argument("--output-dir", "-o", default="data/incoming",
                        help="Output directory")
    parser.add_argument("--rules", "-r", default="configs/relevance_rules.json",
                        help="Relevance rules config")
    return parser.parse_args()


def load_json(filepath):
    """加载 JSON 文件"""
    try:
        with open(filepath, "r") as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Error loading {filepath}: {e}")
        return None


def find_latest_bounty_file(output_dir="data/incoming"):
    """查找最新的 bounty repos 文件"""
    if not os.path.exists(output_dir):
        return None
    files = [f for f in os.listdir(output_dir) if f.startswith("bounty_repos_") and f.endswith(".json")]
    if not files:
        return None
    files.sort(reverse=True)
    return os.path.join(output_dir, files[0])


def load_rules(rules_path):
    """加载相关性规则"""
    rules = load_json(rules_path)
    if not rules:
        # 默认规则
        return {
            "deny_name_keywords": ["starter", "toolkit", "awesome", "docs", "example", "template"],
            "prefer_name_keywords": ["vault", "bridge", "pool", "protocol", "core"],
            "deprioritize_if_fork": True,
            "auto_reject_if_archived": True
        }
    return rules


def check_deny_keywords(project_name, deny_list):
    """检查是否包含拒绝关键词"""
    name_lower = project_name.lower()
    matches = []
    for keyword in deny_list:
        if keyword in name_lower:
            matches.append(keyword)
    return matches


def check_prefer_keywords(project_name, prefer_list):
    """检查是否包含优先关键词"""
    name_lower = project_name.lower()
    matches = []
    for keyword in prefer_list:
        if keyword in name_lower:
            matches.append(keyword)
    return matches


def analyze_github_repo(repo_data):
    """分析 GitHub repo 数据，计算官方性和相关性分数"""
    result = {
        "is_fork": repo_data.get("fork", False),
        "is_archived": repo_data.get("archived", False),
        "is_template": repo_data.get("is_template", False),
        "stars": repo_data.get("stargazers_count", 0),
        "forks": repo_data.get("forks_count", 0),
        "open_issues": repo_data.get("open_issues_count", 0),
        "created_at": repo_data.get("created_at"),
        "updated_at": repo_data.get("updated_at"),
        "has_wiki": repo_data.get("has_wiki", False),
        "has_pages": repo_data.get("has_pages", False),
        "has_discussions": repo_data.get("has_discussions", False),
        "description": repo_data.get("description", ""),
        "org_login": repo_data.get("owner", {}).get("login", ""),
        "org_type": repo_data.get("owner", {}).get("type", ""),
        "default_branch": repo_data.get("default_branch", ""),
    }
    
    # 计算最近更新时间
    try:
        updated = datetime.fromisoformat(result["updated_at"].replace('Z', '+00:00').replace('+00:00', '')) if result["updated_at"] else None
        if updated:
            days_since_update = (datetime.now() - updated).days
            result["days_since_update"] = days_since_update
            result["recently_active"] = days_since_update < 90
        else:
            result["recently_active"] = False
    except:
        result["recently_active"] = False
    
    return result


def calculate_official_score(repo_analysis, rules):
    """计算官方性分数 (0-100)"""
    score = 0
    reasons = []
    
    # 基础分：有 stars
    if repo_analysis.get("stars", 0) > 10:
        score += 10
        reasons.append("has community interest")
    
    # 组织验证
    if repo_analysis.get("org_type") == "Organization":
        score += 20
        reasons.append("official organization")
    
    # 活跃度
    if repo_analysis.get("recently_active"):
        score += 15
        reasons.append("recently active")
    
    # 不是 fork
    if not repo_analysis.get("is_fork"):
        score += 15
        reasons.append("original repo (not fork)")
    else:
        score -= 30
        reasons.append("is fork (-30)")
    
    # 不是归档
    if not repo_analysis.get("is_archived"):
        score += 10
    else:
        score = 0
        reasons.append("archived repo (auto-reject)")
        return score, reasons
    
    # 不是 template
    if not repo_analysis.get("is_template"):
        score += 10
    else:
        score -= 20
        reasons.append("is template repo (-20)")
    
    # 有文档
    if repo_analysis.get("has_wiki") or repo_analysis.get("has_pages"):
        score += 10
        reasons.append("has documentation")
    
    # 有讨论区
    if repo_analysis.get("has_discussions"):
        score += 5
    
    return max(0, min(100, score)), reasons


def calculate_relevance_score(project_name, description, rules):
    """计算相关性分数 (0-100)"""
    score = 0
    reasons = []
    
    # 检查拒绝关键词
    deny_matches = check_deny_keywords(project_name, rules.get("deny_name_keywords", []))
    if deny_matches:
        score -= len(deny_matches) * 20
        reasons.append(f"deny keywords: {deny_matches}")
    else:
        score += 20
        reasons.append("no deny keywords")
    
    # 检查优先关键词
    prefer_matches = check_prefer_keywords(project_name, rules.get("prefer_name_keywords", []))
    if prefer_matches:
        score += len(prefer_matches) * 15
        reasons.append(f"prefer keywords: {prefer_matches}")
    
    # 检查描述
    if description:
        desc_lower = description.lower()
        finance_keywords = ["defi", "finance", "protocol", "token", "contract", "ethereum", "solidity"]
        for kw in finance_keywords:
            if kw in desc_lower:
                score += 5
                break
        reasons.append("has relevant description")
    
    return max(0, min(100, score)), reasons


def determine_scope_status(official_score, relevance_score, repo_analysis, rules):
    """确定 scope 状态"""
    thresholds = rules.get("scope_confidence_thresholds", {})
    
    # 自动拒绝条件
    if repo_analysis.get("is_archived"):
        return "reject", "archived repository"
    
    if official_score == 0 and relevance_score < 20:
        return "reject", "no official signals and low relevance"
    
    # 根据分数判断
    if official_score >= thresholds.get("verified", 80) and relevance_score >= 40:
        return "verified", "high official score and relevant"
    
    if official_score >= thresholds.get("likely", 60) and relevance_score >= 30:
        return "likely", "moderate official score and relevant"
    
    if official_score >= thresholds.get("weak", 40) or relevance_score >= 20:
        return "weak", "some signals but not strong"
    
    return "reject", "insufficient signals"


def determine_action(scope_status, official_score, relevance_score, compatibility="unknown"):
    """确定推荐行动"""
    if scope_status == "reject":
        return "skip"
    
    if compatibility == "unsupported":
        return "skip"
    
    if scope_status == "verified" and official_score >= 70:
        return "scan"
    
    if scope_status == "likely" and official_score >= 50:
        return "scan"
    
    if scope_status == "weak":
        return "manual_review"
    
    return "manual_review"


def verify_target(target, rules):
    """验证单个目标"""
    project_name = target.get("project", "")
    repo_url = target.get("repo_url", "")
    description = target.get("description", "")
    
    # 分析 repo（如果数据可用）
    repo_analysis = analyze_github_repo(target)
    
    # 计算分数
    official_score, official_reasons = calculate_official_score(repo_analysis, rules)
    relevance_score, relevance_reasons = calculate_relevance_score(project_name, description, rules)
    
    # 确定状态
    scope_status, status_reason = determine_scope_status(official_score, relevance_score, repo_analysis, rules)
    
    # 确定行动
    recommended_action = determine_action(scope_status, official_score, relevance_score)
    
    # 构建结果
    result = {
        "project": project_name,
        "repo_url": repo_url,
        "source": target.get("source", "unknown"),
        "bounty_max": target.get("bounty_max"),
        "stars": target.get("stars", 0),
        "scope_status": scope_status,
        "status_reason": status_reason,
        "official_score": official_score,
        "relevance_score": relevance_score,
        "is_fork": repo_analysis.get("is_fork", False),
        "is_archived": repo_analysis.get("is_archived", False),
        "is_template": repo_analysis.get("is_template", False),
        "recently_active": repo_analysis.get("recently_active", False),
        "org_type": repo_analysis.get("org_type", ""),
        "official_reasons": official_reasons,
        "relevance_reasons": relevance_reasons,
        "recommended_action": recommended_action,
        "verified_at": datetime.now().isoformat()
    }
    
    return result


def main():
    """主函数"""
    args = parse_args()
    
    print("=" * 70)
    print("🔍 Bounty Scope Verifier + Human Review Gate")
    print("=" * 70)
    print()
    
    # 加载规则
    print("📋 Loading relevance rules...")
    rules = load_rules(args.rules)
    print(f"   Deny keywords: {len(rules.get('deny_name_keywords', []))}")
    print(f"   Prefer keywords: {len(rules.get('prefer_name_keywords', []))}")
    
    # 查找输入文件
    if args.input:
        input_file = args.input
    else:
        input_file = find_latest_bounty_file(args.output_dir)
    
    if not input_file or not os.path.exists(input_file):
        print("❌ No bounty repos file found")
        return 1
    
    print(f"\n📂 Loading: {input_file}")
    data = load_json(input_file)
    if not data:
        return 1
    
    # 获取 repos
    all_repos = data.get("new_bounties", []) + data.get("existing_bounties", [])
    
    # 按 source 过滤
    if args.source != "all":
        all_repos = [r for r in all_repos if r.get("source") == args.source]
    
    print(f"   Repos to verify: {len(all_repos)}")
    
    if not all_repos:
        print("⚠️  No repos to verify")
        return 0
    
    # 验证每个 repo
    print("\n🔍 Verifying targets...")
    verified_targets = []
    
    for i, repo in enumerate(all_repos, 1):
        print(f"   {i}/{len(all_repos)}: {repo['project']}", end=" ")
        
        result = verify_target(repo, rules)
        verified_targets.append(result)
        
        status_emoji = {
            "verified": "✅",
            "likely": "🟢",
            "weak": "🟡",
            "reject": "❌"
        }.get(result["scope_status"], "❓")
        
        print(f"{status_emoji} {result['scope_status']} (official:{result['official_score']}, relevance:{result['relevance_score']}) -> {result['recommended_action']}")
    
    # 分类统计
    by_status = {}
    by_action = {}
    for t in verified_targets:
        status = t["scope_status"]
        action = t["recommended_action"]
        by_status[status] = by_status.get(status, 0) + 1
        by_action[action] = by_action.get(action, 0) + 1
    
    print("\n" + "=" * 70)
    print("📊 Verification Summary")
    print("=" * 70)
    print("\nBy Scope Status:")
    for status, count in sorted(by_status.items(), key=lambda x: -x[1]):
        emoji = {"verified": "✅", "likely": "🟢", "weak": "🟡", "reject": "❌"}.get(status, "❓")
        print(f"   {emoji} {status}: {count}")
    
    print("\nBy Recommended Action:")
    for action, count in sorted(by_action.items(), key=lambda x: -x[1]):
        emoji = {"scan": "✅", "manual_review": "🔍", "skip": "⏭️"}.get(action, "❓")
        print(f"   {emoji} {action}: {count}")
    
    # 保存结果
    Path(args.output_dir).mkdir(parents=True, exist_ok=True)
    output_file = os.path.join(args.output_dir, f"verified_targets_{datetime.now().strftime('%Y%m%d')}.json")
    
    output_data = {
        "generated_at": datetime.now().isoformat(),
        "source_filter": args.source,
        "total_verified": len(verified_targets),
        "by_status": by_status,
        "by_action": by_action,
        "verified_targets": verified_targets
    }
    
    with open(output_file, "w") as f:
        json.dump(output_data, f, indent=2)
    
    print(f"\n💾 Saved to: {output_file}")
    
    # 显示 top 候选
    scan_candidates = [t for t in verified_targets if t["recommended_action"] == "scan"]
    scan_candidates.sort(key=lambda x: (x["official_score"] + x["relevance_score"]), reverse=True)
    
    if scan_candidates:
        print(f"\n🎯 Top Scan Candidates ({len(scan_candidates)}):")
        for i, t in enumerate(scan_candidates[:5], 1):
            print(f"   {i}. {t['project']} (official:{t['official_score']}, relevance:{t['relevance_score']})")
            print(f"      {t['status_reason']}")
    
    print("\n" + "=" * 70)
    print("📌 Next steps:")
    print("   1. Review: cat " + output_file)
    print("   2. Select: python3 scripts/select_daily_targets.py")
    print("   3. Approve: python3 scripts/approve_daily_targets.py")
    print("=" * 70)
    
    return 0


if __name__ == "__main__":
    exit(main())
