#!/usr/bin/env python3
"""
select_daily_targets.py
每日利润目标选择器

从 bounty discovery 结果中筛选最有价值的 repo，每天只扫描 2-3 个目标。

评分公式：
  score = (bounty_max_score * 5) + (repo_stars / 100) + (protocol_risk * 10) + recency_bonus

用法：
  python3 scripts/select_daily_targets.py
  python3 scripts/select_daily_targets.py --input data/incoming/bounty_repos_20260311.json
  python3 scripts/select_daily_targets.py --top 3
"""

import argparse
import json
import os
import re
from datetime import datetime, timedelta
from pathlib import Path


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Select daily bounty targets")
    parser.add_argument("--input", "-i", help="Input bounty repos JSON file (auto-detect if not set)")
    parser.add_argument("--output-dir", "-o", default="data/incoming", help="Output directory")
    parser.add_argument("--top", "-n", type=int, default=3, help="Number of targets to select (default: 3)")
    parser.add_argument("--watchlist", "-w", default="configs/watchlist.json", help="Watchlist for dedup")
    return parser.parse_args()


def find_latest_bounty_file(input_dir="data/incoming"):
    """查找最新的 bounty repos 文件"""
    if not os.path.exists(input_dir):
        return None
    
    files = [f for f in os.listdir(input_dir) if f.startswith("bounty_repos_") and f.endswith(".json")]
    if not files:
        return None
    
    # 按文件名排序（日期倒序）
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


def get_existing_repos(watchlist_path):
    """获取已存在的 repo 集合"""
    watchlist = load_json(watchlist_path) or {"watchlist": []}
    existing = set()
    for item in watchlist.get("watchlist", []):
        repo_url = item.get("repo_url", "").lower().rstrip('/')
        if repo_url:
            existing.add(repo_url.replace('https://', '').replace('http://', ''))
    return existing


def find_latest_classified_file(input_dir="data/incoming"):
    """查找最新的 discovery classified 文件"""
    if not os.path.exists(input_dir):
        return None
    files = [f for f in os.listdir(input_dir) if f.startswith("discovery_classified_") and f.endswith(".json")]
    if not files:
        return None
    files.sort(reverse=True)
    return os.path.join(input_dir, files[0])


def parse_bounty_amount(bounty_str):
    """解析赏金金额"""
    if not bounty_str:
        return 0
    
    # 提取数字
    match = re.search(r'[\d,.]+[kKmM]?', str(bounty_str))
    if not match:
        return 0
    
    amount_str = match.group().replace(',', '').replace('.', '')
    
    # 处理 k/m 后缀
    if amount_str.lower().endswith('k'):
        return int(amount_str[:-1]) * 1000
    elif amount_str.lower().endswith('m'):
        return int(amount_str[:-1]) * 1000000
    else:
        try:
            return int(amount_str)
        except:
            return 0


def get_protocol_risk(protocol_type):
    """获取协议风险权重"""
    risk_map = {
        "bridge": 5,
        "vault": 5,
        "lending": 4,
        "dex": 3,
        "derivatives": 3,
        "staking": 3,
        "oracle": 3,
        "stablecoin": 4,
        "nft": 2,
        "governance": 2,
        "library": 1,
        "unknown": 2
    }
    return risk_map.get(protocol_type.lower(), 2)


def detect_protocol_type(project_name, description=""):
    """检测协议类型"""
    text = (project_name + " " + (description or "")).lower()
    
    if any(x in text for x in ["bridge", "cross", "layerzero", "wormhole"]):
        return "bridge"
    if any(x in text for x in ["vault", "yield", "farm", "yearn", "convex"]):
        return "vault"
    if any(x in text for x in ["lend", "borrow", "loan", "aave", "compound"]):
        return "lending"
    if any(x in text for x in ["stable", "usd", "dai", "usdc", "ethena"]):
        return "stablecoin"
    if any(x in text for x in ["swap", "dex", "amm", "exchange", "uni", "sushi"]):
        return "dex"
    if any(x in text for x in ["perp", "future", "deriv", "margin"]):
        return "derivatives"
    if any(x in text for x in ["stake", "restake", "eigen", "lido"]):
        return "staking"
    if any(x in text for x in ["oracle", "price", "chainlink"]):
        return "oracle"
    if any(x in text for x in ["nft", "erc721", "erc1155"]):
        return "nft"
    if any(x in text for x in ["govern", "dao", "vote"]):
        return "governance"
    if any(x in text for x in ["lib", "util", "helper", "openzeppelin"]):
        return "library"
    
    return "unknown"


def calculate_recency_bonus(repo_data):
    """计算新仓库奖励（6个月内）"""
    created_at = repo_data.get("created_at") or repo_data.get("discovered_at")
    if not created_at:
        return 0
    
    try:
        # 解析日期
        created = datetime.fromisoformat(created_at.replace('Z', '+00:00').replace('+00:00', ''))
        now = datetime.now()
        
        # 如果在6个月内
        if (now - created) < timedelta(days=180):
            return 10
    except:
        pass
    
    return 0


def find_latest_verified_file(output_dir="data/incoming"):
    """查找最新的 verified targets 文件"""
    if not os.path.exists(output_dir):
        return None
    files = [f for f in os.listdir(output_dir) if f.startswith("verified_targets_") and f.endswith(".json")]
    if not files:
        return None
    files.sort(reverse=True)
    return os.path.join(output_dir, files[0])


def calculate_score(repo):
    """计算 repo 评分（带 scope 验证）"""
    # 基础分数
    bounty_amount = parse_bounty_amount(repo.get("bounty_max"))
    bounty_score = min(bounty_amount / 1000, 100) * 5
    
    stars = repo.get("stars") or 0
    stars_score = stars / 100
    
    protocol_type = detect_protocol_type(repo.get("project", ""), repo.get("description", ""))
    protocol_risk = get_protocol_risk(protocol_type)
    risk_score = protocol_risk * 10
    
    recency_bonus = calculate_recency_bonus(repo)
    
    # Scope 验证 bonus
    verified_bonus = 0
    official_bonus = 0
    relevance_bonus = 0
    
    scope_status = repo.get("scope_status", "unknown")
    official_score = repo.get("official_score", 0)
    relevance_score = repo.get("relevance_score", 0)
    
    # Scope 状态 bonus
    if scope_status == "verified":
        verified_bonus = 20
    elif scope_status == "likely":
        verified_bonus = 10
    elif scope_status == "weak":
        verified_bonus = 0
    elif scope_status == "reject":
        verified_bonus = -50  # 大幅降权
    
    # Official score bonus (max 15)
    official_bonus = min(official_score / 100 * 15, 15)
    
    # Relevance score bonus (max 10)
    relevance_bonus = min(relevance_score / 100 * 10, 10)
    
    # Fork 降权
    fork_penalty = 0
    if repo.get("is_fork"):
        fork_penalty = -20
    
    total_score = bounty_score + stars_score + risk_score + recency_bonus + verified_bonus + official_bonus + relevance_bonus + fork_penalty
    
    return {
        "total": round(total_score, 1),
        "bounty": round(bounty_score, 1),
        "stars": round(stars_score, 1),
        "protocol_risk": round(risk_score, 1),
        "recency": recency_bonus,
        "verified_bonus": round(verified_bonus, 1),
        "official_bonus": round(official_bonus, 1),
        "relevance_bonus": round(relevance_bonus, 1),
        "fork_penalty": fork_penalty,
        "protocol_type": protocol_type,
        "scope_status": scope_status
    }


def generate_reason(score_breakdown, repo):
    """生成选择原因"""
    reasons = []
    
    if score_breakdown["bounty"] > 50:
        reasons.append("high bounty")
    if score_breakdown["protocol_risk"] >= 40:
        reasons.append(f"{score_breakdown['protocol_type']} protocol")
    if score_breakdown["recency"] > 0:
        reasons.append("new repo")
    if (repo.get("stars") or 0) > 100:
        reasons.append("popular")
    
    # Scope 相关
    scope_status = score_breakdown.get("scope_status", "unknown")
    if scope_status == "verified":
        reasons.append("verified scope")
    elif scope_status == "likely":
        reasons.append("likely official")
    
    if score_breakdown.get("verified_bonus", 0) >= 20:
        reasons.append("high verification")
    
    if score_breakdown.get("fork_penalty", 0) < 0:
        reasons.append("⚠️ is fork")
    
    if not reasons:
        reasons.append("balanced score")
    
    return " + ".join(reasons)


def main():
    """主函数"""
    args = parse_args()
    
    print("=" * 70)
    print("🎯 Daily Profit Target Selector (with Scope Verification)")
    print("=" * 70)
    print(f"Top {args.top} targets will be selected")
    print()
    
    # 优先查找 verified targets 文件
    verified_file = find_latest_verified_file(args.output_dir)
    classified_file = find_latest_classified_file(args.output_dir)
    
    # 首先尝试使用 discovery_classified 文件
    if classified_file and not args.input:
        print(f"📂 Using classified targets: {classified_file}")
        data = load_json(classified_file)
        if data:
            # 优先从 investigate 中选择，不足则从 watchlist 补充
            investigate = data.get("investigate", [])
            watchlist = data.get("watchlist", [])
            
            print(f"   🔴 Investigate: {len(investigate)}")
            print(f"   🟡 Watchlist: {len(watchlist)}")
            
            # 合并，investigate 在前
            all_repos = investigate + watchlist
            print(f"   Total candidates: {len(all_repos)}")
            source = "classified"
        else:
            all_repos = []
            source = None
    elif verified_file and not args.input:
        print(f"📂 Using verified targets: {verified_file}")
        data = load_json(verified_file)
        if data:
            # 过滤掉 reject 的，只使用 scan 和 manual_review 的
            all_repos = [t for t in data.get("verified_targets", []) 
                        if t.get("scope_status") != "reject" 
                        and t.get("recommended_action") != "skip"]
            print(f"   Verified candidates: {len(all_repos)}")
            source = "verified"
        else:
            all_repos = []
            source = None
    else:
        # 回退到 bounty repos
        if args.input:
            input_file = args.input
        else:
            input_file = find_latest_bounty_file()
        
        if not input_file or not os.path.exists(input_file):
            print("❌ No bounty repos file found")
            print("   Run: python3 scripts/discover_bounties.py --source all")
            print("   Then: python3 scripts/verify_bounty_scope.py")
            return 1
        
        print(f"📂 Loading: {input_file}")
        data = load_json(input_file)
        if not data:
            return 1
        
        all_repos = data.get("new_bounties", []) + data.get("existing_bounties", [])
        source = "bounty"
    
    print(f"   Total repos: {len(all_repos)}")
    
    # 获取已存在的 repos（用于去重）
    existing_repos = get_existing_repos(args.watchlist)
    print(f"   Existing in watchlist: {len(existing_repos)}")
    
    # 计算分数并去重
    scored_repos = []
    seen = set()
    rejected = []
    
    for repo in all_repos:
        repo_url = repo.get("repo_url", "").lower().rstrip('/')
        normalized = repo_url.replace('https://', '').replace('http://', '')
        
        if normalized in seen or normalized in existing_repos:
            continue
        seen.add(normalized)
        
        # 资格门槛检查
        scope_status = repo.get("scope_status", "unknown")
        official_score = repo.get("official_score", 0)
        is_fork = repo.get("is_fork", False)
        
        # 自动拒绝条件
        if scope_status == "reject":
            rejected.append((repo["project"], "scope_status: reject"))
            continue
        
        # 资格门槛：official_score < 30 且不是 verified 的不进入 top 3 候选
        if official_score < 30 and scope_status not in ["verified", "likely"]:
            # 仍然计算分数，但标记为 weak
            pass
        
        score_breakdown = calculate_score(repo)
        scored_repos.append({
            "repo": repo,
            "score": score_breakdown
        })
    
    print(f"   After dedup: {len(scored_repos)}")
    if rejected:
        print(f"   Auto-rejected: {len(rejected)}")
        for name, reason in rejected[:5]:
            print(f"      - {name}: {reason}")
    
    if not scored_repos:
        print("\n⚠️  No new repos to select")
        print("   Falling back to watchlist selection...")
        
        # 从 watchlist 中选择尚未扫描或需要重新扫描的项目
        watchlist = load_json(args.watchlist) or {"watchlist": []}
        fallback_repos = []
        
        for item in watchlist.get("watchlist", []):
            if not item.get("enabled", True):
                continue
            
            # 选择标准：高优先级 + 未扫描或扫描次数少
            priority = item.get("priority", "low")
            run_count = item.get("run_count", 0)
            last_status = item.get("last_status", "ready")
            
            if priority in ["high", "medium"] and (run_count < 2 or last_status != "reviewed"):
                # 转换为 repo 格式
                repo = {
                    "project": item["project"],
                    "repo_url": item["repo_url"],
                    "source": item.get("source", "watchlist"),
                    "bounty_max": None,
                    "stars": item.get("last_top_score", 0),
                    "description": item.get("notes", ""),
                    "scope_status": "verified",  # watchlist 中的项目视为已验证
                    "official_score": 80 if priority == "high" else 60,
                    "relevance_score": 80,
                    "is_fork": False,
                    "protocol_type": item.get("protocol_type", "unknown")
                }
                fallback_repos.append(repo)
        
        print(f"   Watchlist candidates: {len(fallback_repos)}")
        
        if not fallback_repos:
            print("❌ No candidates from watchlist either")
            return 0
        
        # 计算分数
        for repo in fallback_repos:
            score_breakdown = calculate_score(repo)
            scored_repos.append({
                "repo": repo,
                "score": score_breakdown
            })
        
        source = "watchlist"
    
    # 按分数排序
    scored_repos.sort(key=lambda x: x["score"]["total"], reverse=True)
    
    # 选择 top N
    selected = scored_repos[:args.top]
    
    print(f"\n{'='*70}")
    print("📊 Score Breakdown (Top Candidates)")
    print("=" * 70)
    
    for i, item in enumerate(scored_repos[:10], 1):
        repo = item["repo"]
        score = item["score"]
        marker = "✅" if i <= args.top else "  "
        scope_emoji = {"verified": "✓", "likely": "~", "weak": "?", "unknown": "?"}.get(score.get('scope_status'), "?")
        print(f"{marker} {i}. {repo['project']} {scope_emoji}")
        print(f"     Total: {score['total']} | Verified: +{score.get('verified_bonus', 0)} | Official: +{score.get('official_bonus', 0)} | Relevance: +{score.get('relevance_bonus', 0)}")
        print(f"     Protocol: {score['protocol_type']} ({score['protocol_risk']}) | Stars: {score['stars']}")
        if repo.get('is_fork'):
            print(f"     ⚠️  Is Fork: -{score.get('fork_penalty', 0)}")
        print()
    
    # 生成输出
    targets = []
    for item in selected:
        repo = item["repo"]
        score = item["score"]
        
        targets.append({
            "project": repo["project"],
            "repo_url": repo["repo_url"],
            "source": repo["source"],
            "score": score["total"],
            "score_breakdown": score,
            "protocol_type": score["protocol_type"],
            "scope_status": score.get("scope_status", "unknown"),
            "official_score": repo.get("official_score", 0),
            "relevance_score": repo.get("relevance_score", 0),
            "is_fork": repo.get("is_fork", False),
            "bounty_max": repo.get("bounty_max"),
            "stars": repo.get("stars", 0),
            "reason": generate_reason(score, repo),
            "selected_at": datetime.now().isoformat()
        })
    
    # 保存输出
    Path(args.output_dir).mkdir(parents=True, exist_ok=True)
    output_file = os.path.join(args.output_dir, f"daily_targets_{datetime.now().strftime('%Y%m%d')}.json")
    
    output_data = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "generated_at": datetime.now().isoformat(),
        "total_candidates": len(scored_repos),
        "selected_count": len(targets),
        "targets": targets
    }
    
    with open(output_file, "w") as f:
        json.dump(output_data, f, indent=2)
    
    print("=" * 70)
    print("✅ Daily Targets Selected")
    print("=" * 70)
    print(f"\n📁 Saved to: {output_file}")
    print(f"\n🎯 Top {len(targets)} Targets for Today:")
    print()
    
    for i, t in enumerate(targets, 1):
        print(f"{i}. {t['project']}")
        print(f"   Score: {t['score']}")
        print(f"   Protocol: {t['protocol_type']}")
        print(f"   Reason: {t['reason']}")
        print(f"   Repo: {t['repo_url']}")
        print()
    
    print("📌 Next step:")
    print("   python3 scripts/run_daily_pipeline.py")
    
    return 0


if __name__ == "__main__":
    exit(main())
