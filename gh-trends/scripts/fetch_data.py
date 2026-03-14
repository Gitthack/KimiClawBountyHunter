#!/usr/bin/env python3
"""
获取 GitHub Trending 项目
"""

import requests
import json
from datetime import datetime
from pathlib import Path

BASE_DIR = Path("/root/.openclaw/workspace/gh-trends")

def fetch_trending_repos():
    """获取 GitHub Trending 仓库"""
    print("🔥 正在获取 GitHub Trending...")
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "text/html"
    }
    
    repos = []
    
    try:
        resp = requests.get("https://github.com/trending", headers=headers, timeout=30)
        
        if resp.status_code == 200:
            html = resp.text
            
            # 使用更简单的正则匹配 trending 仓库
            import re
            # 匹配格式: /owner/repo
            pattern = r'<h2[^>]*>\s*<a[^>]*href="/([^/]+/[^/"]+)"'
            matches = re.findall(pattern, html)
            
            # 去重
            seen = set()
            repo_names = []
            for match in matches:
                if match not in seen and not any(x in match for x in ['features', 'marketplace', 'pricing']):
                    seen.add(match)
                    repo_names.append(match)
                    if len(repo_names) >= 10:
                        break
            
            print(f"  ✅ 找到 {len(repo_names)} 个 trending 项目")
            
            # 获取详细信息
            for repo_name in repo_names[:10]:
                try:
                    api_url = f"https://api.github.com/repos/{repo_name}"
                    api_resp = requests.get(api_url, headers={
                        "User-Agent": "Mozilla/5.0",
                        "Accept": "application/vnd.github.v3+json"
                    }, timeout=10)
                    
                    if api_resp.status_code == 200:
                        repo_data = api_resp.json()
                        repos.append({
                            "name": repo_data.get("full_name"),
                            "description": repo_data.get("description") or "暂无描述",
                            "stars": repo_data.get("stargazers_count", 0),
                            "forks": repo_data.get("forks_count", 0),
                            "language": repo_data.get("language") or "未知",
                            "url": repo_data.get("html_url")
                        })
                        print(f"    ✓ {repo_name}")
                except Exception as e:
                    print(f"    ✗ {repo_name}: {e}")
                    continue
        else:
            print(f"  ❌ 获取失败: {resp.status_code}")
            
    except Exception as e:
        print(f"  ❌ 错误: {e}")
    
    return repos

def main():
    print("═" * 50)
    print("  🔥 GitHub Trending 获取器")
    print(f"  📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("═" * 50)
    print()
    
    trending = fetch_trending_repos()
    
    # 保存
    today = datetime.now().strftime("%Y-%m-%d")
    data_dir = BASE_DIR / "data"
    data_dir.mkdir(exist_ok=True)
    
    output = {
        "日期": today,
        "生成时间": datetime.now().isoformat(),
        "热门项目": trending
    }
    
    filepath = data_dir / f"{today}.json"
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print()
    print(f"💾 已保存: {filepath}")
    print(f"📊 共 {len(trending)} 个项目")
    
    return output

if __name__ == "__main__":
    main()
