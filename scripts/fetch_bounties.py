#!/usr/bin/env python3
"""
fetch_bounties.py
自动从主流 Web3 bounty 平台收集新的 repo

支持平台：
- Immunefi (https://immunefi.com/explore/)
- Sherlock (https://app.sherlock.xyz/)
- Code4rena (https://code4rena.com/)

用法：
  python3 scripts/fetch_bounties.py
  python3 scripts/fetch_bounties.py --platform immunefi
  python3 scripts/fetch_bounties.py --dry-run
"""

import argparse
import json
import os
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin, urlparse

# 尝试导入 requests，如果不可用则使用标准库
try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False
    print("⚠️  requests not installed, using urllib")


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Fetch bounty repos from Web3 platforms")
    parser.add_argument("--platform", "-p", choices=["immunefi", "sherlock", "code4rena", "all"],
                        default="all", help="Platform to fetch from")
    parser.add_argument("--dry-run", "-d", action="store_true",
                        help="Preview only, don't modify watchlist")
    parser.add_argument("--output-dir", "-o", default="data/incoming",
                        help="Output directory for new bounties")
    parser.add_argument("--watchlist", "-w", default="configs/watchlist.json",
                        help="Watchlist config path")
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
            existing.add(repo_url.lower().rstrip('/'))
    return existing


def fetch_url(url, headers=None):
    """获取 URL 内容"""
    if HAS_REQUESTS:
        try:
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            return response.text
        except Exception as e:
            print(f"❌ Error fetching {url}: {e}")
            return None
    else:
        # 使用 urllib 作为备选
        try:
            import urllib.request
            req = urllib.request.Request(url, headers=headers or {})
            with urllib.request.urlopen(req, timeout=30) as response:
                return response.read().decode('utf-8')
        except Exception as e:
            print(f"❌ Error fetching {url}: {e}")
            return None


def parse_immunefi():
    """
    解析 Immunefi 页面
    注意：实际实现可能需要使用 Selenium/Playwright 处理动态内容
    这里提供一个基于静态 HTML 解析的示例框架
    """
    print("\n🔍 Fetching Immunefi bounties...")
    
    url = "https://immunefi.com/explore/"
    html = fetch_url(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    })
    
    if not html:
        return []
    
    bounties = []
    
    # 注意：实际的 Immunefi 页面使用 JavaScript 动态加载
    # 这里提供一个基于常见模式的解析示例
    # 实际使用时可能需要：
    # 1. 使用 browser 工具获取渲染后的页面
    # 2. 或者使用 Immunefi API（如果有）
    
    # 示例：从 HTML 中提取项目信息（假设静态 HTML 包含这些数据）
    # 实际模式需要根据真实页面结构调整
    
    # 模拟一些示例数据用于演示
    # 在实际实现中，这里应该是真实的解析逻辑
    print("   ⚠️  Immunefi 页面使用动态加载，需要浏览器渲染")
    print("   💡 建议：使用 browser 工具获取渲染后的页面")
    
    return bounties


def parse_sherlock():
    """解析 Sherlock 页面"""
    print("\n🔍 Fetching Sherlock contests...")
    
    url = "https://app.sherlock.xyz/"
    html = fetch_url(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    })
    
    if not html:
        return []
    
    bounties = []
    
    # Sherlock 也是动态加载
    print("   ⚠️  Sherlock 页面使用动态加载，需要浏览器渲染")
    
    return bounties


def parse_code4rena():
    """解析 Code4rena 页面"""
    print("\n🔍 Fetching Code4rena contests...")
    
    # Code4rena 有公开的 contests 页面
    url = "https://code4rena.com/contests"
    html = fetch_url(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    })
    
    if not html:
        return []
    
    bounties = []
    
    # 动态加载
    print("   ⚠️  Code4rena 页面使用动态加载，需要浏览器渲染")
    
    return bounties


def detect_protocol_type(project_name, repo_url):
    """根据项目名称和 URL 检测协议类型"""
    name_lower = project_name.lower()
    
    if any(x in name_lower for x in ["lend", "borrow", "loan", "morpho", "aave", "compound"]):
        return "lending"
    if any(x in name_lower for x in ["swap", "dex", "amm", "uni", "curve", "balanc", "sushi"]):
        return "dex"
    if any(x in name_lower for x in ["bridge", "cross", "layerzero", "wormhole", "hop"]):
        return "bridge"
    if any(x in name_lower for x in ["vault", "yield", "yearn", "convex", "beefy"]):
        return "vault"
    if any(x in name_lower for x in ["stake", "restake", "eigen", "lido", "rocket"]):
        return "staking"
    if any(x in name_lower for x in ["oracle", "chainlink", "pyth", "band"]):
        return "oracle"
    if any(x in name_lower for x in ["governance", "governor", "snapshot", "dao"]):
        return "governance"
    if any(x in name_lower for x in ["perp", "future", "deriv", "gmx", "dydx"]):
        return "derivatives"
    
    return "unknown"


def detect_risk_tier(bounty_max, protocol_type):
    """根据赏金上限和协议类型检测风险等级"""
    # 解析赏金金额
    if not bounty_max:
        return "medium"
    
    # 提取数字部分
    numbers = re.findall(r'[\d,]+', str(bounty_max))
    if not numbers:
        return "medium"
    
    amount_str = numbers[0].replace(',', '')
    try:
        amount = int(amount_str)
    except:
        return "medium"
    
    # 根据金额判断
    if amount >= 1000000:  # $1M+
        return "high"
    elif amount >= 100000:  # $100K+
        return "high"
    elif amount >= 50000:  # $50K+
        return "medium"
    else:
        return "low"


def create_watchlist_entry(bounty, compatibility="unknown"):
    """创建 watchlist 条目"""
    protocol_type = detect_protocol_type(bounty["project"], bounty.get("repo_url", ""))
    risk_tier = detect_risk_tier(bounty.get("bounty_max"), protocol_type)
    
    return {
        "project": bounty["project"].lower().replace(" ", "-").replace("_", "-"),
        "repo_url": bounty.get("repo_url", ""),
        "source": bounty["source"],
        "protocol_type": protocol_type,
        "priority": "high",  # bounty 项目默认高优先级
        "risk_tier": risk_tier,
        "enabled": True,
        "scan_compatibility": compatibility,
        "preferred_scanner": "slither",
        "notes": f"Added from {bounty['source']}. Bounty: {bounty.get('bounty_max', 'N/A')}",
        "last_run_at": None,
        "last_status": "ready",
        "run_count": 0,
        "last_top_score": None
    }


def fetch_bounties_with_browser(platform):
    """
    使用 browser 工具获取动态加载的页面
    这是一个占位函数，实际使用时需要调用 browser tool
    """
    print(f"\n🌐 Using browser to fetch {platform}...")
    print("   This requires browser automation (not implemented in this script)")
    print("   Use: browser open + browser snapshot to get rendered page")
    return []


def main():
    """主函数"""
    args = parse_args()
    
    print("=" * 70)
    print("🎯 Bounty Source Harvester")
    print("=" * 70)
    print(f"Platform: {args.platform}")
    print(f"Dry run: {args.dry_run}")
    print()
    
    # 加载 watchlist
    print("📋 Loading watchlist...")
    watchlist = load_watchlist(args.watchlist)
    existing_repos = get_existing_repos(watchlist)
    print(f"   Existing repos: {len(existing_repos)}")
    
    # 收集 bounty
    all_bounties = []
    
    if args.platform in ["immunefi", "all"]:
        # 尝试静态解析
        immunefi_bounties = parse_immunefi()
        if not immunefi_bounties:
            print("   💡 Tip: Use browser tool for Immunefi")
        all_bounties.extend(immunefi_bounties)
    
    if args.platform in ["sherlock", "all"]:
        sherlock_bounties = parse_sherlock()
        if not sherlock_bounties:
            print("   💡 Tip: Use browser tool for Sherlock")
        all_bounties.extend(sherlock_bounties)
    
    if args.platform in ["code4rena", "all"]:
        code4rena_bounties = parse_code4rena()
        if not code4rena_bounties:
            print("   💡 Tip: Use browser tool for Code4rena")
        all_bounties.extend(code4rena_bounties)
    
    # 如果没有获取到任何 bounty，说明需要浏览器渲染
    if not all_bounties:
        print("\n" + "=" * 70)
        print("⚠️  No bounties fetched from static HTML")
        print("=" * 70)
        print()
        print("These platforms use JavaScript dynamic loading.")
        print("To fetch bounties, you need to:")
        print()
        print("1. Use browser tool to open the page:")
        print("   browser open --url https://immunefi.com/explore/")
        print()
        print("2. Get the rendered page:")
        print("   browser snapshot --format html > /tmp/immunefi.html")
        print()
        print("3. Parse the HTML manually or extend this script")
        print()
        print("Or use the platform APIs if available.")
        print("=" * 70)
        return 1
    
    # 分类 bounty
    new_bounties = []
    existing_bounties = []
    
    for bounty in all_bounties:
        repo_url = bounty.get("repo_url", "").lower().rstrip('/')
        if repo_url in existing_repos:
            existing_bounties.append(bounty)
        else:
            new_bounties.append(bounty)
    
    # 生成报告
    print("\n" + "=" * 70)
    print("📊 Fetch Report")
    print("=" * 70)
    print(f"   Total bounties fetched: {len(all_bounties)}")
    print(f"   ✅ New repos: {len(new_bounties)}")
    print(f"   ⏭️  Already in watchlist: {len(existing_bounties)}")
    
    if existing_bounties:
        print("\n   Existing projects:")
        for b in existing_bounties[:5]:  # 只显示前5个
            print(f"      - {b['project']}")
        if len(existing_bounties) > 5:
            print(f"      ... and {len(existing_bounties) - 5} more")
    
    # 保存到文件
    Path(args.output_dir).mkdir(parents=True, exist_ok=True)
    output_file = os.path.join(args.output_dir, f"new_bounties_{datetime.now().strftime('%Y%m%d')}.json")
    
    output_data = {
        "generated_at": datetime.now().isoformat(),
        "platform": args.platform,
        "total_fetched": len(all_bounties),
        "new_count": len(new_bounties),
        "existing_count": len(existing_bounties),
        "new_bounties": new_bounties,
        "existing_bounties": existing_bounties
    }
    
    with open(output_file, "w") as f:
        json.dump(output_data, f, indent=2)
    
    print(f"\n💾 Saved to: {output_file}")
    
    # 添加到 watchlist
    if new_bounties and not args.dry_run:
        print("\n📝 Adding new bounties to watchlist...")
        for bounty in new_bounties:
            entry = create_watchlist_entry(bounty)
            watchlist["watchlist"].append(entry)
            print(f"   ➕ {entry['project']} ({entry['protocol_type']}, {entry['risk_tier']})")
        
        if save_watchlist(watchlist, args.watchlist):
            print(f"\n✅ Watchlist updated: {args.watchlist}")
        else:
            print(f"\n❌ Failed to update watchlist")
            return 1
    elif new_bounties and args.dry_run:
        print("\n📝 Dry run - would add to watchlist:")
        for bounty in new_bounties:
            entry = create_watchlist_entry(bounty)
            print(f"   ➕ {entry['project']} ({entry['protocol_type']}, {entry['risk_tier']})")
    
    print("\n" + "=" * 70)
    print("✅ Bounty fetch complete")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    exit(main())
