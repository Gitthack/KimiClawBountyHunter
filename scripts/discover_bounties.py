#!/usr/bin/env python3
"""
discover_bounties.py
多数据源 bounty 发现系统

支持数据源：
- GitHub API (search repositories)
- Immunefi GraphQL API
- Sherlock audit repos
- Code4rena contest repos

用法：
  python3 scripts/discover_bounties.py --source github
  python3 scripts/discover_bounties.py --source immunefi
  python3 scripts/discover_bounties.py --source sherlock
  python3 scripts/discover_bounties.py --source code4rena
  python3 scripts/discover_bounties.py --source all
"""

import argparse
import json
import os
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

# 尝试导入 requests
try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False
    print("⚠️  requests not installed, using urllib")


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Discover bounty repos from multiple sources")
    parser.add_argument("--source", "-s", 
                        choices=["github", "immunefi", "sherlock", "code4rena", "all"],
                        default="all", 
                        help="Data source to use")
    parser.add_argument("--dry-run", "-d", action="store_true",
                        help="Preview only, don't modify watchlist")
    parser.add_argument("--output-dir", "-o", default="data/incoming",
                        help="Output directory")
    parser.add_argument("--watchlist", "-w", default="configs/watchlist.json",
                        help="Watchlist config path")
    parser.add_argument("--github-token", default=os.getenv("GITHUB_TOKEN"),
                        help="GitHub API token (or set GITHUB_TOKEN env)")
    return parser.parse_args()


def load_watchlist(watchlist_path):
    """加载 watchlist"""
    if not os.path.exists(watchlist_path):
        return {"watchlist": []}
    try:
        with open(watchlist_path, "r") as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Error loading watchlist: {e}")
        return {"watchlist": []}


def save_watchlist(watchlist, watchlist_path):
    """保存 watchlist"""
    try:
        with open(watchlist_path, "w") as f:
            json.dump(watchlist, f, indent=2)
        return True
    except Exception as e:
        print(f"❌ Error saving watchlist: {e}")
        return False


def get_existing_repos(watchlist):
    """获取已存在的 repo URL 集合"""
    existing = set()
    for item in watchlist.get("watchlist", []):
        repo_url = item.get("repo_url", "")
        if repo_url:
            # 标准化 URL
            normalized = repo_url.lower().rstrip('/').replace('https://', '').replace('http://', '')
            existing.add(normalized)
    return existing


def http_get(url, headers=None, timeout=30):
    """HTTP GET 请求"""
    if HAS_REQUESTS:
        try:
            response = requests.get(url, headers=headers, timeout=timeout)
            if response.status_code == 200:
                return response.json() if 'application/json' in response.headers.get('content-type', '') else response.text
            else:
                print(f"   HTTP {response.status_code}: {url}")
                return None
        except Exception as e:
            print(f"   Error: {e}")
            return None
    else:
        # 使用 urllib
        try:
            import urllib.request
            req = urllib.request.Request(url, headers=headers or {})
            with urllib.request.urlopen(req, timeout=timeout) as response:
                data = response.read().decode('utf-8')
                try:
                    return json.loads(data)
                except:
                    return data
        except Exception as e:
            print(f"   Error: {e}")
            return None


def http_post(url, data, headers=None, timeout=30):
    """HTTP POST 请求"""
    if HAS_REQUESTS:
        try:
            response = requests.post(url, json=data, headers=headers, timeout=timeout)
            if response.status_code == 200:
                return response.json()
            else:
                print(f"   HTTP {response.status_code}: {url}")
                return None
        except Exception as e:
            print(f"   Error: {e}")
            return None
    else:
        try:
            import urllib.request
            req = urllib.request.Request(url, data=json.dumps(data).encode(), 
                                         headers={**(headers or {}), 'Content-Type': 'application/json'},
                                         method='POST')
            with urllib.request.urlopen(req, timeout=timeout) as response:
                return json.loads(response.read().decode('utf-8'))
        except Exception as e:
            print(f"   Error: {e}")
            return None


def discover_github(github_token=None):
    """
    使用 GitHub API 搜索 DeFi/Smart Contract 项目
    """
    print("\n🔍 Discovering from GitHub API...")
    
    if not HAS_REQUESTS:
        print("   ⚠️  requests library required for GitHub API")
        return []
    
    headers = {"Accept": "application/vnd.github.v3+json"}
    if github_token:
        headers["Authorization"] = f"token {github_token}"
    
    # 搜索查询
    queries = [
        "defi protocol language:solidity stars:>100",
        "smart contract audit language:solidity stars:>50",
        "vault strategy language:solidity stars:>30",
        "bridge protocol language:solidity",
        "lending protocol language:solidity"
    ]
    
    all_repos = []
    seen = set()
    
    for query in queries:
        url = f"https://api.github.com/search/repositories?q={query}&sort=stars&order=desc&per_page=30"
        
        try:
            response = requests.get(url, headers=headers, timeout=30)
            if response.status_code == 200:
                data = response.json()
                items = data.get("items", [])
                
                for item in items:
                    repo_url = item.get("html_url", "")
                    if repo_url and repo_url not in seen:
                        seen.add(repo_url)
                        all_repos.append({
                            "project": item.get("name", "").lower().replace(" ", "-"),
                            "repo_url": repo_url,
                            "source": "github",
                            "stars": item.get("stargazers_count", 0),
                            "language": item.get("language", "unknown"),
                            "description": item.get("description", "")[:100] if item.get("description") else "",
                            "bounty_max": None,  # GitHub 不知道 bounty
                            "discovered_at": datetime.now().isoformat()
                        })
            elif response.status_code == 403:
                print("   ⚠️  GitHub API rate limit exceeded. Use --github-token")
                break
            else:
                print(f"   HTTP {response.status_code}")
        except Exception as e:
            print(f"   Error: {e}")
    
    print(f"   ✅ Found {len(all_repos)} repos from GitHub")
    return all_repos


def discover_immunefi():
    """
    从 Immunefi 公开页面获取 bounty 项目列表
    使用网页解析方式（GraphQL API 已不可用）
    """
    print("\n🔍 Discovering from Immunefi...")
    
    # 从 Immunefi explore 页面获取项目列表
    url = "https://immunefi.com/bug-bounty/"
    
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; BountyDiscovery/1.0)"
        }
        
        if HAS_REQUESTS:
            response = requests.get(url, headers=headers, timeout=30)
            html = response.text if response.status_code == 200 else ""
        else:
            import urllib.request
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=30) as r:
                html = r.read().decode('utf-8')
        
        if not html:
            print("   ⚠️  Could not fetch Immunefi page")
            return []
        
        # 解析项目链接 - 从页面中提取 /bug-bounty/PROJECT/information/ 格式
        import re
        
        # 提取项目 slug
        pattern = r'/bug-bounty/([^/]+)/information/'
        matches = re.findall(pattern, html)
        
        # 去重并保持顺序
        seen = set()
        unique_slugs = []
        for slug in matches:
            if slug and slug not in seen and slug not in ['information', 'explore']:
                seen.add(slug)
                unique_slugs.append(slug)
        
        # 获取部分热门项目的 GitHub 链接（硬编码映射常用项目）
        known_repos = {
            "ssvnetwork": "https://github.com/ssv-network/ssv-network",
            "ens": "https://github.com/ensdomains/ens-contracts",
            "lombard-finance": "https://github.com/lombard-finance",
            "aave": "https://github.com/aave/aave-v3-core",
            "compound": "https://github.com/compound-finance/compound-protocol",
            "uniswap": "https://github.com/Uniswap/v3-core",
            "curve": "https://github.com/curvefi/curve-contract",
            "balancer": "https://github.com/balancer/balancer-v2-monorepo",
            "convex": "https://github.com/convex-eth/platform",
            "makerdao": "https://github.com/makerdao/dss",
            "liquity": "https://github.com/liquity/dev",
            "eigenlayer": "https://github.com/Layr-Labs/eigenlayer-contracts",
            "pendle": "https://github.com/pendle-finance/pendle-core",
            "etherfi": "https://github.com/etherfi-protocol/smart-contracts",
            "renzoprotocol": "https://github.com/Renzo-Protocol/contracts",
            "rocketpool": "https://github.com/rocket-pool/rocketpool",
            "lido": "https://github.com/lidofinance/lido-dao",
            "frax": "https://github.com/FraxFinance",
            "chainlink": "https://github.com/smartcontractkit/chainlink",
            "layerzero": "https://github.com/LayerZero-Labs/LayerZero-v2",
            "wormhole": "https://github.com/wormhole-foundation/wormhole",
            "axelar": "https://github.com/axelarnetwork/axelar-cgp-solidity",
            "stargate": "https://github.com/stargate-protocol/stargate",
            "multichain": "https://github.com/anyswap",
            "celer": "https://github.com/celer-network",
            "across": "https://github.com/across-protocol/contracts",
            "hop": "https://github.com/hop-protocol/hop",
            "synapse": "https://github.com/synapsecns",
            "optimism": "https://github.com/ethereum-optimism/optimism",
            "arbitrum": "https://github.com/OffchainLabs/nitro-contracts",
            "base": "https://github.com/base-org/contracts",
            "zksync": "https://github.com/matter-labs/zksync-era",
            "polygon": "https://github.com/0xPolygon",
            "scroll": "https://github.com/scroll-tech/scroll-contracts",
            "linea": "https://github.com/Consensys/linea-contracts",
            "taiko": "https://github.com/taikoxyz/taiko-mono",
            "mantle": "https://github.com/mantlenetworkio",
        }
        
        results = []
        for slug in unique_slugs[:50]:  # 限制前50个项目
            repo_url = known_repos.get(slug.lower(), "")
            if repo_url:
                results.append({
                    "project": slug.lower().replace("-", "_"),
                    "repo_url": repo_url,
                    "source": "immunefi",
                    "bounty_max": None,  # 需要从详情页获取
                    "vault_tvl": None,
                    "protocol_type": "unknown",
                    "website": f"https://immunefi.com/bug-bounty/{slug}/information/",
                    "discovered_at": datetime.now().isoformat()
                })
        
        print(f"   ✅ Found {len(results)} bounty programs from Immunefi")
        return results
        
    except Exception as e:
        print(f"   ⚠️  Immunefi error: {e}")
        print("   💡 Falling back to known Immunefi projects")
        # 返回已知的高价值 Immunefi 项目
        fallback_results = []
        for name, repo in list(known_repos.items())[:15]:
            fallback_results.append({
                "project": name,
                "repo_url": repo,
                "source": "immunefi",
                "bounty_max": None,
                "vault_tvl": None,
                "protocol_type": "unknown",
                "website": f"https://immunefi.com/bug-bounty/{name}/information/",
                "discovered_at": datetime.now().isoformat()
            })
        return fallback_results


def discover_sherlock():
    """
    从 Sherlock GitHub org 获取 audit repos
    """
    print("\n🔍 Discovering from Sherlock GitHub org...")
    
    # Sherlock audit repos
    url = "https://api.github.com/orgs/sherlock-audit/repos?sort=updated&per_page=100"
    
    headers = {"Accept": "application/vnd.github.v3+json"}
    
    try:
        data = http_get(url, headers)
        if not data or not isinstance(data, list):
            print("   ⚠️  No repos found from Sherlock")
            return []
        
        results = []
        for repo in data:
            repo_url = repo.get("html_url", "")
            name = repo.get("name", "")
            
            # 跳过非 contest repo
            if "contest" not in name.lower() and "audit" not in name.lower():
                continue
            
            results.append({
                "project": name.lower().replace(" ", "-"),
                "repo_url": repo_url,
                "source": "sherlock",
                "bounty_max": None,  # 需要单独获取
                "description": repo.get("description", ""),
                "discovered_at": datetime.now().isoformat()
            })
        
        print(f"   ✅ Found {len(results)} audit repos from Sherlock")
        return results
    except Exception as e:
        print(f"   ⚠️  Sherlock error: {e}")
        return []


def discover_code4rena():
    """
    从 Code4rena GitHub org 获取 contest repos
    """
    print("\n🔍 Discovering from Code4rena GitHub org...")
    
    # Code4rena repos
    url = "https://api.github.com/orgs/code-423n4/repos?sort=updated&per_page=100"
    
    headers = {"Accept": "application/vnd.github.v3+json"}
    
    try:
        data = http_get(url, headers)
        if not data or not isinstance(data, list):
            print("   ⚠️  No repos found from Code4rena")
            return []
        
        results = []
        for repo in data:
            repo_url = repo.get("html_url", "")
            name = repo.get("name", "")
            
            # 只保留 contest repo
            if not name.startswith("202") and "-" not in name:
                continue
            
            results.append({
                "project": name.lower().replace(" ", "-"),
                "repo_url": repo_url,
                "source": "code4rena",
                "bounty_max": None,
                "description": repo.get("description", ""),
                "discovered_at": datetime.now().isoformat()
            })
        
        print(f"   ✅ Found {len(results)} contest repos from Code4rena")
        return results
    except Exception as e:
        print(f"   ⚠️  Code4rena error: {e}")
        return []


def detect_protocol_type(project_name, description=""):
    """检测协议类型"""
    text = (project_name + " " + (description or "")).lower()
    
    if any(x in text for x in ["lend", "borrow", "loan"]):
        return "lending"
    if any(x in text for x in ["swap", "dex", "amm", "exchange"]):
        return "dex"
    if any(x in text for x in ["bridge", "cross"]):
        return "bridge"
    if any(x in text for x in ["vault", "yield", "farm"]):
        return "vault"
    if any(x in text for x in ["stake", "restake"]):
        return "staking"
    if any(x in text for x in ["oracle", "price"]):
        return "oracle"
    if any(x in text for x in ["deriv", "perp", "future"]):
        return "derivatives"
    
    return "unknown"


def detect_risk_tier(bounty_max, stars=0):
    """检测风险等级"""
    # 根据赏金判断
    if bounty_max:
        amount_str = str(bounty_max).replace(",", "").replace("$", "").replace("k", "000").replace("m", "000000")
        try:
            amount = int(re.findall(r'\d+', amount_str)[0])
            if amount >= 100000:
                return "high"
            elif amount >= 50000:
                return "medium"
        except:
            pass
    
    # 根据 stars 判断
    if stars > 500:
        return "high"
    elif stars > 100:
        return "medium"
    
    return "low"


def classify_bounty(bounty):
    """
    分类 bounty 为 investigate / watchlist / ignore
    
    investigate: 高优先级，立即分析
    watchlist: 中等优先级，后续关注
    ignore: 低优先级，忽略
    """
    project_name = bounty.get("project", "").lower()
    description = (bounty.get("description", "") or "").lower()
    protocol_type = detect_protocol_type(project_name, description)
    bounty_max = bounty.get("bounty_max")
    
    # 解析赏金金额
    bounty_amount = 0
    if bounty_max:
        import re
        match = re.search(r'[\d,.]+[kKmM]?', str(bounty_max))
        if match:
            amount_str = match.group().replace(',', '').replace('.', '')
            if amount_str.lower().endswith('k'):
                bounty_amount = int(amount_str[:-1]) * 1000
            elif amount_str.lower().endswith('m'):
                bounty_amount = int(amount_str[:-1]) * 1000000
            else:
                try:
                    bounty_amount = int(amount_str)
                except:
                    pass
    
    # Ignore 规则
    ignore_patterns = [
        "starter", "toolkit", "docs", "example", "demo", 
        "sdk", "template", "awesome", "playground", "mock",
        "vulnerable", "hack", "ctf", "exercise", "tutorial",
        "training", "practice", "learning", "education"
    ]
    
    if any(p in project_name for p in ignore_patterns):
        return "ignore", f"Ignore pattern match: {project_name}"
    
    # Investigate 规则
    high_value_protocols = ["bridge", "vault", "lending", "stablecoin"]
    if protocol_type in high_value_protocols and bounty_amount >= 100000:
        return "investigate", f"High value {protocol_type} with ${bounty_amount:,} bounty"
    
    if protocol_type in high_value_protocols and bounty_amount >= 50000:
        return "investigate", f"High value {protocol_type} protocol"
    
    # Watchlist 规则
    medium_value_protocols = ["dex", "staking", "derivatives"]
    if protocol_type in medium_value_protocols and bounty_amount >= 50000:
        return "watchlist", f"Medium value {protocol_type} with ${bounty_amount:,} bounty"
    
    if protocol_type in medium_value_protocols:
        return "watchlist", f"Medium value {protocol_type} protocol"
    
    # 默认 ignore
    return "ignore", f"Low priority: {protocol_type}"


def create_watchlist_entry(bounty):
    """创建 watchlist 条目"""
    protocol_type = detect_protocol_type(
        bounty.get("project", ""),
        bounty.get("description", "")
    )
    
    risk_tier = detect_risk_tier(
        bounty.get("bounty_max"),
        bounty.get("stars", 0)
    )
    
    # 根据 source 确定 priority
    source_priority = {
        "immunefi": "high",
        "sherlock": "high",
        "code4rena": "high",
        "github": "medium"
    }
    
    notes = f"Discovered from {bounty['source']}"
    if bounty.get("bounty_max"):
        notes += f". Bounty: {bounty['bounty_max']}"
    if bounty.get("stars"):
        notes += f". Stars: {bounty['stars']}"
    
    return {
        "project": bounty["project"],
        "repo_url": bounty["repo_url"],
        "source": bounty["source"],
        "protocol_type": protocol_type,
        "priority": source_priority.get(bounty["source"], "medium"),
        "risk_tier": risk_tier,
        "enabled": True,
        "scan_compatibility": "unknown",
        "preferred_scanner": "slither",
        "notes": notes,
        "last_run_at": None,
        "last_status": "ready",
        "run_count": 0,
        "last_top_score": None
    }


def main():
    """主函数"""
    args = parse_args()
    
    print("=" * 70)
    print("🎯 Multi-Source Bounty Discovery")
    print("=" * 70)
    print(f"Source: {args.source}")
    print(f"Dry run: {args.dry_run}")
    print()
    
    # 加载 watchlist
    print("📋 Loading watchlist...")
    watchlist = load_watchlist(args.watchlist)
    existing_repos = get_existing_repos(watchlist)
    print(f"   Existing repos: {len(existing_repos)}")
    
    # 收集所有 bounty
    all_bounties = []
    
    if args.source in ["github", "all"]:
        github_bounties = discover_github(args.github_token)
        all_bounties.extend(github_bounties)
    
    if args.source in ["immunefi", "all"]:
        immunefi_bounties = discover_immunefi()
        all_bounties.extend(immunefi_bounties)
    
    if args.source in ["sherlock", "all"]:
        sherlock_bounties = discover_sherlock()
        all_bounties.extend(sherlock_bounties)
    
    if args.source in ["code4rena", "all"]:
        code4rena_bounties = discover_code4rena()
        all_bounties.extend(code4rena_bounties)
    
    # 去重和分类
    new_bounties = []
    existing_bounties = []
    seen = set()
    
    for bounty in all_bounties:
        # 标准化 repo URL
        repo_url = bounty.get("repo_url", "")
        normalized = repo_url.lower().rstrip('/').replace('https://', '').replace('http://', '')
        
        if normalized in seen:
            continue
        seen.add(normalized)
        
        if normalized in existing_repos:
            existing_bounties.append(bounty)
        else:
            new_bounties.append(bounty)
    
    # 生成报告
    print("\n" + "=" * 70)
    print("📊 Discovery Report")
    print("=" * 70)
    
    # 统计各平台
    source_counts = {}
    for b in all_bounties:
        src = b.get("source", "unknown")
        source_counts[src] = source_counts.get(src, 0) + 1
    
    print("\nBy Source:")
    for src, count in sorted(source_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"   {src}: {count}")
    
    print(f"\nTotal discovered: {len(all_bounties)}")
    print(f"✅ New repos: {len(new_bounties)}")
    print(f"⏭️  Already in watchlist: {len(existing_bounties)}")
    
    # 分类新的 bounty
    classified = {"investigate": [], "watchlist": [], "ignore": []}
    
    for bounty in new_bounties:
        classification, reason = classify_bounty(bounty)
        bounty["classification"] = classification
        bounty["classification_reason"] = reason
        classified[classification].append(bounty)
    
    print("\n📊 Classification:")
    print(f"   🔴 Investigate: {len(classified['investigate'])}")
    print(f"   🟡 Watchlist: {len(classified['watchlist'])}")
    print(f"   ⚪ Ignore: {len(classified['ignore'])}")
    
    # 显示新的 bounty
    if new_bounties:
        print("\nNew Bounties:")
        for i, b in enumerate(new_bounties[:10], 1):
            emoji = {"investigate": "🔴", "watchlist": "🟡", "ignore": "⚪"}.get(b.get("classification"), "⚪")
            print(f"   {i}. {emoji} [{b['source']}] {b['project']}")
            if b.get('bounty_max'):
                print(f"       Bounty: {b['bounty_max']}")
            if b.get('classification'):
                print(f"       Class: {b['classification']} - {b.get('classification_reason', '')}")
        if len(new_bounties) > 10:
            print(f"   ... and {len(new_bounties) - 10} more")
    
    # 保存到文件
    Path(args.output_dir).mkdir(parents=True, exist_ok=True)
    output_file = os.path.join(args.output_dir, f"bounty_repos_{datetime.now().strftime('%Y%m%d')}.json")
    
    output_data = {
        "generated_at": datetime.now().isoformat(),
        "source": args.source,
        "total_discovered": len(all_bounties),
        "new_count": len(new_bounties),
        "existing_count": len(existing_bounties),
        "source_breakdown": source_counts,
        "classification": {
            "investigate": len(classified['investigate']),
            "watchlist": len(classified['watchlist']),
            "ignore": len(classified['ignore'])
        },
        "new_bounties": new_bounties,
        "existing_bounties": existing_bounties
    }
    
    with open(output_file, "w") as f:
        json.dump(output_data, f, indent=2)
    
    print(f"\n💾 Saved to: {output_file}")
    
    # 保存分类结果
    classified_file = os.path.join(args.output_dir, f"discovery_classified_{datetime.now().strftime('%Y%m%d')}.json")
    classified_data = {
        "generated_at": datetime.now().isoformat(),
        "summary": {
            "total": len(new_bounties),
            "investigate": len(classified['investigate']),
            "watchlist": len(classified['watchlist']),
            "ignore": len(classified['ignore'])
        },
        "investigate": [
            {
                "project": b["project"],
                "repo_url": b["repo_url"],
                "source": b["source"],
                "bounty_max": b.get("bounty_max"),
                "protocol_type": detect_protocol_type(b["project"], b.get("description", "")),
                "classification": b["classification"],
                "reason": b["classification_reason"]
            }
            for b in classified['investigate']
        ],
        "watchlist": [
            {
                "project": b["project"],
                "repo_url": b["repo_url"],
                "source": b["source"],
                "bounty_max": b.get("bounty_max"),
                "protocol_type": detect_protocol_type(b["project"], b.get("description", "")),
                "classification": b["classification"],
                "reason": b["classification_reason"]
            }
            for b in classified['watchlist']
        ],
        "ignored": [
            {
                "project": b["project"],
                "repo_url": b["repo_url"],
                "reason": b["classification_reason"]
            }
            for b in classified['ignore'][:20]  # 只保存前20个
        ]
    }
    
    with open(classified_file, "w") as f:
        json.dump(classified_data, f, indent=2)
    
    print(f"💾 Classified saved to: {classified_file}")
    
    # 添加到 watchlist
    if new_bounties and not args.dry_run:
        print("\n📝 Adding new bounties to watchlist...")
        added = 0
        for bounty in new_bounties:
            entry = create_watchlist_entry(bounty)
            watchlist["watchlist"].append(entry)
            added += 1
            print(f"   ➕ {entry['project']} ({entry['protocol_type']}, {entry['risk_tier']})")
        
        if save_watchlist(watchlist, args.watchlist):
            print(f"\n✅ Added {added} repos to watchlist")
        else:
            print(f"\n❌ Failed to update watchlist")
            return 1
    elif new_bounties and args.dry_run:
        print("\n📝 Dry run - would add to watchlist:")
        for bounty in new_bounties[:5]:
            entry = create_watchlist_entry(bounty)
            print(f"   ➕ {entry['project']} ({entry['protocol_type']}, {entry['risk_tier']})")
        if len(new_bounties) > 5:
            print(f"   ... and {len(new_bounties) - 5} more")
    
    print("\n" + "=" * 70)
    print("✅ Bounty discovery complete")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    exit(main())
