#!/usr/bin/env python3
"""
Generate GitHub Trends Report
生成格式化的 GitHub 趋势报告 - X/Telegram 发布格式
"""

import json
import re
from datetime import datetime
from pathlib import Path


def translate_desc(desc, name):
    """将描述翻译为自然中文一句话简介"""
    if not desc:
        desc = ""
    
    # 常见技术词汇映射
    tech_terms = {
        "ai": "人工智能",
        "agent": "智能体",
        "agents": "智能体",
        "llm": "大语言模型",
        "api": "接口",
        "framework": "框架",
        "library": "库",
        "tool": "工具",
        "platform": "平台",
        "automation": "自动化",
        "bot": "机器人",
        "chatbot": "聊天机器人",
        "voice": "语音",
        "speech": "语音",
        "synthesis": "合成",
        "hedge fund": "对冲基金",
        "trading": "交易",
        "prediction": "预测",
        "swarm": "群体",
        "intelligence": "智能",
        "security": "安全",
        "testing": "测试",
        "prompt": "提示词",
        "web": "网页",
        "browser": "浏览器",
        "interface": "界面",
        "control": "控制",
        "natural language": "自然语言"
    }
    
    desc_lower = desc.lower()
    
    # 根据仓库名和描述智能匹配中文简介
    name_lower = name.lower()
    
    # 安全工具类项目
    if "payloadsallthethings" in name_lower or "payload" in name_lower:
        return "渗透测试与CTF竞赛常用攻击载荷和绕过技术合集"
    
    if "mitmproxy" in name_lower:
        return "交互式HTTPS中间人代理工具，支持渗透测试与流量分析"
    
    if "owasp" in name_lower or "cheatsheet" in name_lower:
        return "OWASP安全备忘单系列，提供应用安全最佳实践指南"
    
    if "algo" in name_lower and "vpn" in desc_lower:
        return "云端个人VPN自动化部署工具，一键搭建私有网络"
    
    if "hosts" in name_lower and "stevenblack" in name_lower:
        return "广告拦截与恶意网站屏蔽的Hosts文件集合"
    
    if "openzeppelin" in name_lower:
        return "业界标准的安全智能合约开发库与模板集合"
    
    if "authentik" in name_lower:
        return "开源身份认证与访问管理解决方案"
    
    if "db-gpt" in name_lower or "dbgpt" in name_lower:
        return "基于大语言模型的数据库应用开发框架与智能代理"
    
    if "fail2ban" in name_lower:
        return "服务器入侵防御工具，自动封禁暴力破解攻击IP"
    
    if "quivr" in name_lower:
        return "生成式AI应用RAG框架，快速集成大语言模型能力"
    
    # AI/Agent 类项目
    if "agency" in name_lower or "agent" in name_lower:
        if "full-stack" in desc_lower or "complete" in desc_lower:
            return "一站式人工智能代理服务平台，整合多种开发工具与智能体能力"
        return "智能体开发与任务自动化框架"
    
    if "fish" in name_lower and "speech" in name_lower:
        return "业界领先的开源语音合成工具，支持高质量文本转语音"
    
    if "hedge" in name_lower or "fund" in name_lower:
        return "AI驱动的对冲基金模拟系统，自动化交易策略分析"
    
    if "miro" in name_lower or "swarm" in desc_lower:
        return "简洁通用的群体智能预测引擎，支持多领域数据预测分析"
    
    if "prompt" in name_lower:
        return "提示词与AI应用安全测试工具，支持红队渗透与漏洞检测"
    
    if "page" in name_lower and "agent" in name_lower:
        return "自然语言控制网页界面的浏览器自动化代理工具"
    
    if "superpower" in name_lower:
        return "实用的智能体技能框架与软件工程方法论体系"
    
    if "hermes" in name_lower:
        return "可随用户成长的自适应智能体系统，持续进化"
    
    if "astr" in name_lower and "bot" in name_lower:
        return "支持多平台接入的即时通讯机器人基础设施框架"
    
    # 通用处理：替换英文术语
    translated = desc
    for en, cn in tech_terms.items():
        translated = re.sub(r'\b' + re.escape(en) + r'\b', cn, translated, flags=re.IGNORECASE)
    
    # 清理并截断
    translated = translated.strip()
    if len(translated) > 40:
        translated = translated[:38] + "..."
    
    if not translated or len(translated) < 10:
        return "开源项目，提供实用的开发工具与功能"
    
    return translated


def format_number(num):
    """格式化数字，添加千分位"""
    return f"{num:,}"


def generate_report(data_file):
    """生成趋势报告 - X/Telegram 格式"""
    
    with open(data_file) as f:
        data = json.load(f)
    
    date = data.get('date', datetime.now().strftime('%Y-%m-%d'))
    trends = data.get('data', {})
    
    report_lines = []
    
    # 标题
    report_lines.append("🌅 GitHub 每日热门趋势")
    report_lines.append(f"📅 {date}")
    report_lines.append("")
    report_lines.append("🔥 今日 GitHub 热门项目 Top 10")
    report_lines.append("")
    
    # 收集所有项目
    all_repos = []
    
    # 从各个分类收集
    for category in ['top_solidity', 'defi', 'security_tools']:
        for repo in trends.get(category, {}).get('items', []):
            all_repos.append(repo)
    
    # 去重并排序（按 stars）
    seen = set()
    unique_repos = []
    for repo in all_repos:
        name = repo.get('full_name', '')
        if name and name not in seen:
            seen.add(name)
            unique_repos.append(repo)
    
    unique_repos.sort(key=lambda x: x.get('stargazers_count', 0), reverse=True)
    
    # 取前 10
    top_repos = unique_repos[:10]
    
    # 格式化每个项目
    for i, repo in enumerate(top_repos, 1):
        name = repo.get('full_name', 'unknown/unknown')
        desc = repo.get('description', '') or ''
        stars = repo.get('stargazers_count', 0)
        forks = repo.get('forks_count', 0)
        lang = repo.get('language', 'Unknown') or 'Unknown'
        
        # 翻译描述
        cn_desc = translate_desc(desc, name)
        
        # 构建项目信息（4行）
        report_lines.append(f"{i}. {name}")
        report_lines.append(f"🔗 https://github.com/{name}")
        report_lines.append(f"📝 {cn_desc}")
        report_lines.append(f"⭐ {format_number(stars)} | 🍴 {format_number(forks)} | 🔧 {lang}")
        
        # 项目之间空一行（最后一个除外）
        if i < len(top_repos):
            report_lines.append("")
    
    # 结尾
    report_lines.append("")
    report_lines.append("📌 数据来源: https://github.com/trending")
    report_lines.append("🤖 每日自动整理")
    
    return "\n".join(report_lines)


def save_report(report_text, date):
    """保存报告"""
    trends_dir = Path("data/trends")
    trends_dir.mkdir(parents=True, exist_ok=True)
    
    filepath = trends_dir / f"{date}_report.txt"
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(report_text)
    
    return filepath


def main():
    today = datetime.now().strftime('%Y-%m-%d')
    data_file = Path("data/trends") / f"{today}.json"
    
    if not data_file.exists():
        # 尝试找最新的数据文件
        trends_dir = Path("data/trends")
        if trends_dir.exists():
            json_files = sorted([f for f in trends_dir.glob("*.json") if not f.name.endswith("_report.json")], reverse=True)
            if json_files:
                data_file = json_files[0]
                print(f"📁 使用最新数据文件: {data_file}")
    
    if not data_file.exists():
        print(f"❌ 数据文件不存在: {data_file}")
        print("请先运行: python3 scripts/fetch_github_trends.py")
        return None
    
    print("📝 生成趋势报告...")
    report = generate_report(data_file)
    
    # 保存
    date = data_file.stem
    filepath = save_report(report, date)
    print(f"✅ 报告已保存: {filepath}")
    
    # 输出到控制台
    print("\n" + report)
    
    return filepath


if __name__ == "__main__":
    main()
