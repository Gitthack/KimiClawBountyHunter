#!/usr/bin/env python3
"""
生成华语 GitHub 趋势报告
"""

import json
from datetime import datetime
from pathlib import Path

def format_repo(repo):
    """格式化仓库信息"""
    name = repo.get('full_name', '未知')
    desc = repo.get('description', '暂无描述') or '暂无描述'
    stars = repo.get('stargazers_count', 0)
    forks = repo.get('forks_count', 0)
    lang = repo.get('language', '未知')
    url = repo.get('html_url', '')
    
    # 截断描述
    if len(desc) > 60:
        desc = desc[:57] + "..."
    
    return {
        'name': name,
        'desc': desc,
        'stars': stars,
        'forks': forks,
        'lang': lang,
        'url': url
    }

def generate_chinese_report(data_file):
    """生成华语报告"""
    
    with open(data_file) as f:
        data = json.load(f)
    
    date = data.get('date', datetime.now().strftime('%Y-%m-%d'))
    trends = data.get('data', {})
    
    lines = []
    
    # 标题
    lines.append(f"🌅 GitHub 每日趋势早报")
    lines.append(f"📅 {date}")
    lines.append("")
    lines.append("═" * 40)
    lines.append("")
    
    # 1. 今日概览
    new_solidity = trends.get('new_solidity', {}).get('items', [])
    top_solidity = trends.get('top_solidity', {}).get('items', [])
    security = trends.get('security_tools', {}).get('items', [])
    defi = trends.get('defi', {}).get('items', [])
    
    lines.append("📊 今日数据")
    lines.append(f"  • 新 Solidity 项目: {len(new_solidity)} 个")
    lines.append(f"  • 热门 Solidity 项目: {len(top_solidity)} 个")
    lines.append(f"  • 安全工具: {len(security)} 个")
    lines.append(f"  • DeFi 项目: {len(defi)} 个")
    lines.append("")
    lines.append("─" * 40)
    lines.append("")
    
    # 2. 热门 Solidity 项目
    lines.append("🔥 热门 Solidity 项目 Top 5")
    lines.append("")
    
    if top_solidity:
        for i, repo in enumerate(top_solidity[:5], 1):
            r = format_repo(repo)
            lines.append(f"{i}. {r['name']}")
            lines.append(f"   {r['desc']}")
            lines.append(f"   ⭐ {r['stars']:,} | 🍴 {r['forks']:,}")
            lines.append("")
    else:
        lines.append("   暂无数据")
    
    lines.append("─" * 40)
    lines.append("")
    
    # 3. 安全工具
    lines.append("🛡️ 安全工具推荐")
    lines.append("")
    
    if security:
        for repo in security[:3]:
            r = format_repo(repo)
            lines.append(f"• {r['name']}")
            lines.append(f"  {r['desc']}")
            lines.append(f"  ⭐ {r['stars']:,} | 🔧 {r['lang']}")
            lines.append("")
    else:
        lines.append("   暂无数据")
    
    lines.append("─" * 40)
    lines.append("")
    
    # 4. DeFi 项目
    lines.append("💰 DeFi 项目")
    lines.append("")
    
    if defi:
        for repo in defi[:3]:
            r = format_repo(repo)
            lines.append(f"• {r['name']}")
            lines.append(f"  {r['desc']}")
            lines.append(f"  ⭐ {r['stars']:,}")
            lines.append("")
    else:
        lines.append("   暂无数据")
    
    lines.append("═" * 40)
    lines.append("")
    
    # 5. Bounty 提醒
    lines.append("🎯 值得关注")
    lines.append("")
    
    high_star = []
    for cat in ['top_solidity', 'defi']:
        for r in trends.get(cat, {}).get('items', []):
            if r.get('stargazers_count', 0) > 1000:
                high_star.append(r)
    
    if high_star:
        lines.append("高星项目（可能有 Bounty）：")
        for repo in high_star[:3]:
            r = format_repo(repo)
            lines.append(f"• {r['name']} (⭐ {r['stars']:,})")
    else:
        lines.append("今日无特别推荐")
    
    lines.append("")
    lines.append("═" * 40)
    lines.append("")
    lines.append("🤖 自动生成的每日趋势报告")
    
    return "\n".join(lines)

def main():
    today = datetime.now().strftime('%Y-%m-%d')
    data_file = Path("data/trends") / f"{today}.json"
    
    if not data_file.exists():
        print(f"❌ 找不到数据文件: {data_file}")
        return
    
    print("📝 生成华语报告...")
    report = generate_chinese_report(data_file)
    
    # 保存
    output = Path("data/trends") / f"{today}_report_cn.md"
    with open(output, 'w') as f:
        f.write(report)
    
    print(f"✅ 已保存: {output}")
    print("\n" + "="*50)
    print(report)
    print("="*50)

if __name__ == "__main__":
    main()
