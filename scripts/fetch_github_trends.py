#!/usr/bin/env python3
"""
GitHub Trends Fetcher
获取真实的 GitHub 趋势数据 - Solidity/Security/Web3 相关
"""

import requests
import json
from datetime import datetime, timedelta
from pathlib import Path

# GitHub API (无需 token，但有速率限制)
GITHUB_API = "https://api.github.com"

# 搜索查询 - 关注 Web3/Security/Solidity
QUERIES = {
    "solidity_created": "language:solidity created:>2026-03-11",
    "solidity_stars": "language:solidity stars:>100",
    "security_tools": "topic:security-tools language:python OR language:rust",
    "web3_defi": "topic:defi language:solidity",
    "audits": "topic:audit language:solidity",
}

def fetch_github_search(query, sort="stars", order="desc", per_page=10):
    """搜索 GitHub repositories"""
    url = f"{GITHUB_API}/search/repositories"
    headers = {
        "Accept": "application/vnd.github.v3+json"
    }
    params = {
        "q": query,
        "sort": sort,
        "order": order,
        "per_page": per_page
    }
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=30)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"API Error: {response.status_code} - {response.text[:200]}")
            return None
    except Exception as e:
        print(f"Request Error: {e}")
        return None

def fetch_trending_repos():
    """获取热门仓库（使用搜索模拟趋势）"""
    results = {}
    
    # 1. 最新创建的 Solidity 项目
    print("🔍 搜索: 24h 内创建的 Solidity 项目...")
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    query_new = f"language:solidity created:>{yesterday}"
    results["new_solidity"] = fetch_github_search(query_new, sort="stars", per_page=10)
    
    # 2. 高 Stars 的 Solidity 项目
    print("🔍 搜索: 热门 Solidity 项目...")
    results["top_solidity"] = fetch_github_search("language:solidity stars:>500", per_page=10)
    
    # 3. 安全工具
    print("🔍 搜索: 安全审计工具...")
    results["security_tools"] = fetch_github_search("topic:security language:python stars:>100", per_page=10)
    
    # 4. DeFi 相关
    print("🔍 搜索: DeFi 项目...")
    results["defi"] = fetch_github_search("topic:defi language:solidity stars:>200", per_page=10)
    
    return results

def save_trends(data):
    """保存趋势数据"""
    today = datetime.now().strftime("%Y-%m-%d")
    trends_dir = Path("data/trends")
    trends_dir.mkdir(parents=True, exist_ok=True)
    
    filepath = trends_dir / f"{today}.json"
    
    # 添加元数据
    output = {
        "date": today,
        "generated_at": datetime.now().isoformat(),
        "data": data
    }
    
    with open(filepath, 'w') as f:
        json.dump(output, f, indent=2)
    
    print(f"✅ 趋势数据已保存: {filepath}")
    return filepath

def main():
    print("══════════════════════════════════════════════════════════")
    print("  🔥 GitHub Trends Fetcher")
    print(f"  📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("══════════════════════════════════════════════════════════")
    print()
    
    # 获取数据
    data = fetch_trending_repos()
    
    # 统计
    total_count = 0
    for category, result in data.items():
        if result and 'items' in result:
            count = len(result['items'])
            total_count += count
            print(f"   {category}: {count} repos")
        else:
            print(f"   {category}: no data")
    
    print(f"\n📊 总计: {total_count} repositories")
    
    # 保存
    filepath = save_trends(data)
    
    print(f"\n✅ 完成！数据保存在: {filepath}")
    return filepath

if __name__ == "__main__":
    main()
