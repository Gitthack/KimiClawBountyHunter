#!/usr/bin/env python3
"""
fetch_targets.py
从本地 JSON 读取目标源，输出标准化目标列表。

暂不抓取真实网站，只做结构预留。
"""

import json
import os
from datetime import datetime
from pathlib import Path


def load_sources(config_path="configs/sources.json"):
    """从配置文件加载目标源列表"""
    if not os.path.exists(config_path):
        print(f"❌ Config not found: {config_path}")
        print("   Please copy configs/sources.example.json to configs/sources.json")
        return []
    
    with open(config_path, "r") as f:
        config = json.load(f)
    
    return config.get("sources", [])


def filter_enabled_sources(sources):
    """过滤启用的源"""
    return [s for s in sources if s.get("enabled", False)]


def normalize_target(source):
    """将源信息标准化为目标格式"""
    return {
        "target_id": f"{source['source_name']}-{datetime.now().strftime('%Y%m%d')}",
        "source_name": source["source_name"],
        "source_type": source["source_type"],
        "source_url": source["source_url"],
        "priority": source.get("priority", "medium"),
        "discovered_at": datetime.now().isoformat(),
        "status": "pending",  # pending, fetched, error
        "projects": []  # 待填充
    }


def save_targets(targets, output_dir="data/incoming"):
    """保存标准化目标列表"""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    filename = f"targets_{datetime.now().strftime('%Y-%m-%d')}.json"
    output_path = os.path.join(output_dir, filename)
    
    with open(output_path, "w") as f:
        json.dump({
            "generated_at": datetime.now().isoformat(),
            "total": len(targets),
            "targets": targets
        }, f, indent=2)
    
    return output_path


def main():
    """主函数"""
    print("🎯 Fetch Targets")
    print("-" * 40)
    
    # 1. 加载配置
    sources = load_sources()
    if not sources:
        print("⚠️  No sources configured")
        return
    
    print(f"📋 Loaded {len(sources)} sources")
    
    # 2. 过滤启用的源
    enabled = filter_enabled_sources(sources)
    print(f"✅ Enabled: {len(enabled)}")
    
    # 3. 标准化（暂不抓取真实数据）
    targets = [normalize_target(s) for s in enabled]
    
    # 4. 保存
    output_path = save_targets(targets)
    print(f"💾 Saved to: {output_path}")
    
    # 5. 摘要
    print("-" * 40)
    for t in targets:
        print(f"  • {t['source_name']} ({t['source_type']}) - {t['priority']}")
    
    print(f"\n📌 Next step: Run clone_repo.py to fetch project repos")


if __name__ == "__main__":
    main()
