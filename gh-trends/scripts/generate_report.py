#!/usr/bin/env python3
"""
生成华语 GitHub Trending 报告
自动翻译描述为华语
"""

import json
from datetime import datetime
from pathlib import Path

BASE_DIR = Path("/root/.openclaw/workspace/gh-trends")

# 简单翻译映射表（常见词汇）
TRANSLATIONS = {
    "AI": "人工智能",
    "agent": "代理",
    "agents": "代理",
    "complete": "完整",
    "at your fingertips": "触手可及",
    "frontend": "前端",
    "backend": "后端",
    "simple": "简单",
    "universal": "通用",
    "swarm intelligence": "群体智能",
    "engine": "引擎",
    "test": "测试",
    "prompts": "提示词",
    "red teaming": "红队测试",
    "open source": "开源",
    "framework": "框架",
    "software": "软件",
    "development": "开发",
    "methodology": "方法论",
    "speech": "语音",
    "text to speech": "文本转语音",
    "TTS": "语音合成",
    "hedge fund": "对冲基金",
    "team": "团队",
    "JavaScript": "JavaScript",
    "in-page": "页面内",
    "GUI": "图形界面",
    "control": "控制",
    "web": "网页",
    "interfaces": "界面",
    "chatbot": "聊天机器人",
    "infrastructure": "基础设施",
    "integrates": "集成",
    "grows": "成长",
    "with you": "与你同行",
    "SOTA": "最先进",
    "predict": "预测",
    "pentesting": "渗透测试",
    "security": "安全",
    "automation": "自动化",
    "tool": "工具",
    "library": "库",
    "application": "应用",
    "service": "服务",
    "platform": "平台",
    "solution": "解决方案",
    "system": "系统",
    "model": "模型",
    "language": "语言",
    "natural language": "自然语言",
    "processing": "处理",
    "NLP": "自然语言处理",
    "machine learning": "机器学习",
    "deep learning": "深度学习",
    "neural network": "神经网络",
    "API": "接口",
    "REST": "REST",
    "database": "数据库",
    "server": "服务器",
    "client": "客户端",
    "user": "用户",
    "interface": "界面",
    "UI": "用户界面",
    "UX": "用户体验",
    "design": "设计",
    "build": "构建",
    "create": "创建",
    "make": "制作",
    "generate": "生成",
    "convert": "转换",
    "transform": "转换",
    "analyze": "分析",
    "analysis": "分析",
    "detect": "检测",
    "recognition": "识别",
    "track": "追踪",
    "monitor": "监控",
    "manage": "管理",
    "deploy": "部署",
    "host": "托管",
    "run": "运行",
    "execute": "执行",
    "performance": "性能",
    "speed": "速度",
    "fast": "快速",
    "easy": "简单",
    "powerful": "强大",
    "flexible": "灵活",
    "scalable": "可扩展",
    "lightweight": "轻量级",
    "modern": "现代",
    "advanced": "高级",
    "state of the art": "最先进",
}

def translate_desc(desc):
    """简单翻译描述"""
    if not desc:
        return "暂无描述"
    
    # 转为小写进行匹配
    desc_lower = desc.lower()
    translated = desc
    
    # 替换常见词汇
    for en, zh in TRANSLATIONS.items():
        # 匹配完整单词（忽略大小写）
        import re
        pattern = r'\b' + re.escape(en.lower()) + r'\b'
        translated = re.sub(pattern, zh, translated, flags=re.IGNORECASE)
    
    # 如果翻译后还是英文为主，添加华语前缀
    chinese_chars = sum(1 for c in translated if '\u4e00' <= c <= '\u9fff')
    if chinese_chars < 3:
        # 添加简单的华语说明
        translated = f"【{translated[:50]}...】"
    
    return translated

def generate_report():
    """生成华语报告"""
    today = datetime.now().strftime("%Y-%m-%d")
    data_file = BASE_DIR / "data" / f"{today}.json"
    
    if not data_file.exists():
        print(f"❌ 找不到数据文件: {data_file}")
        return None
    
    with open(data_file, encoding='utf-8') as f:
        data = json.load(f)
    
    trending = data.get("热门项目", [])
    
    lines = []
    lines.append("🌅 GitHub 每日热门趋势")
    lines.append(f"📅 {today}")
    lines.append("")
    lines.append("═" * 55)
    lines.append("")
    
    # 总体趋势
    lines.append("🔥 今日 GitHub 热门项目 Top 10")
    lines.append("")
    
    if trending:
        for i, repo in enumerate(trending[:10], 1):
            name = repo.get("name", "未知")
            desc = repo.get("description", "暂无描述")
            stars = repo.get("stars", 0)
            forks = repo.get("forks", 0)
            lang = repo.get("language", "未知")
            
            # 翻译描述
            zh_desc = translate_desc(desc)
            
            lines.append(f"{i}. {name}")
            # 显示华语描述，限制长度
            if len(zh_desc) > 50:
                zh_desc = zh_desc[:47] + "..."
            lines.append(f"   📝 {zh_desc}")
            lines.append(f"   ⭐ {stars:,} | 🍴 {forks:,} | 🔧 {lang}")
            lines.append("")
    else:
        lines.append("   暂无数据")
    
    lines.append("═" * 55)
    lines.append("")
    lines.append("📌 数据来源: github.com/trending")
    lines.append("🤖 每日自动推送")
    lines.append("")
    lines.append("═" * 55)
    
    return "\n".join(lines)

def save_report(report):
    """保存报告"""
    today = datetime.now().strftime("%Y-%m-%d")
    filepath = BASE_DIR / "data" / f"{today}_report.txt"
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"💾 报告已保存: {filepath}")
    return filepath

def main():
    print("📝 正在生成华语报告（含翻译）...")
    report = generate_report()
    
    if report:
        save_report(report)
        print("\n" + "="*55)
        print(report)
        print("="*55)
        return True
    return False

if __name__ == "__main__":
    main()
