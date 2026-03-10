#!/usr/bin/env python3
"""
fetch_targets.py
从配置读取目标源，生成标准化目标队列。

支持：
- sources.json（平台源）
- watchlist.json（手动维护的目标列表）
- 过滤、排序、生成 queue
"""

import json
import os
from datetime import datetime
from pathlib import Path


def load_json_config(path, example_fallback=True):
    """加载 JSON 配置，支持 fallback 到 example"""
    if not os.path.exists(path):
        if example_fallback:
            example_path = path.replace(".json", ".example.json")
            if os.path.exists(example_path):
                print(f"⚠️  Using example config: {example_path}")
                path = example_path
            else:
                return None
        else:
            return None
    
    try:
        with open(path, "r") as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Error loading {path}: {e}")
        return None


def load_sources(config_path="configs/sources.json"):
    """从 sources.json 加载平台源"""
    config = load_json_config(config_path)
    if not config:
        return []
    return config.get("sources", [])


def load_watchlist(config_path="configs/watchlist.json"):
    """从 watchlist.json 加载手动维护的目标"""
    config = load_json_config(config_path)
    if not config:
        return []
    return config.get("watchlist", [])


def filter_enabled_sources(sources):
    """过滤启用的平台源"""
    return [s for s in sources if s.get("enabled", False)]


def filter_enabled_watchlist(watchlist):
    """过滤启用的 watchlist 条目"""
    return [w for w in watchlist if w.get("enabled", False)]


def normalize_source_target(source):
    """将 source 标准化为目标格式"""
    return {
        "target_id": f"SRC-{source['source_name']}-{datetime.now().strftime('%Y%m%d')}",
        "type": "source",
        "source_name": source["source_name"],
        "source_type": source["source_type"],
        "source_url": source["source_url"],
        "priority": source.get("priority", "medium"),
        "protocol_type": "unknown",
        "repo_url": None,  # 平台源需要后续抓取
        "discovered_at": datetime.now().isoformat(),
        "status": "pending",
        "notes": f"Platform source: {source['source_name']}"
    }


def normalize_watchlist_target(watchlist_item):
    """将 watchlist 条目标准化为目标格式"""
    return {
        "target_id": f"WL-{watchlist_item['project'].upper()}-{datetime.now().strftime('%Y%m%d')}",
        "type": "watchlist",
        "source_name": watchlist_item.get("source", "manual"),
        "source_type": watchlist_item.get("protocol_type", "unknown"),
        "source_url": watchlist_item["repo_url"],
        "priority": watchlist_item.get("priority", "medium"),
        "protocol_type": watchlist_item.get("protocol_type", "unknown"),
        "repo_url": watchlist_item["repo_url"],
        "project": watchlist_item["project"],
        "discovered_at": datetime.now().isoformat(),
        "status": "ready",  # watchlist 条目可直接处理
        "notes": watchlist_item.get("notes", "")
    }


def priority_value(priority_str):
    """将优先级字符串转为数值（用于排序）"""
    priority_map = {
        "critical": 4,
        "high": 3,
        "medium": 2,
        "low": 1
    }
    return priority_map.get(priority_str.lower(), 0)


def generate_target_queue(targets, output_dir="data/incoming"):
    """生成标准化目标队列"""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # 按优先级排序（高 -> 低）
    targets.sort(key=lambda x: priority_value(x.get("priority", "medium")), reverse=True)
    
    filename = f"targets_queue_{datetime.now().strftime('%Y-%m-%d')}.json"
    output_path = os.path.join(output_dir, filename)
    
    # 统计信息
    protocol_types = {}
    sources = {}
    for t in targets:
        pt = t.get("protocol_type", "unknown")
        protocol_types[pt] = protocol_types.get(pt, 0) + 1
        
        src = t.get("source_name", "unknown")
        sources[src] = sources.get(src, 0) + 1
    
    output_data = {
        "generated_at": datetime.now().isoformat(),
        "total_targets": len(targets),
        "stats": {
            "by_protocol_type": protocol_types,
            "by_source": sources
        },
        "targets": targets
    }
    
    with open(output_path, "w") as f:
        json.dump(output_data, f, indent=2)
    
    return output_path, len(targets), protocol_types, sources


def print_summary(total, enabled_sources, enabled_watchlist, protocol_types, sources):
    """打印摘要"""
    print("\n" + "=" * 60)
    print("📊 Target Queue Summary")
    print("=" * 60)
    print(f"   Total targets: {total}")
    print(f"   From sources: {enabled_sources}")
    print(f"   From watchlist: {enabled_watchlist}")
    print()
    print("   By Protocol Type:")
    for pt, count in sorted(protocol_types.items(), key=lambda x: x[1], reverse=True):
        print(f"      {pt}: {count}")
    print()
    print("   By Source:")
    for src, count in sorted(sources.items(), key=lambda x: x[1], reverse=True):
        print(f"      {src}: {count}")


def main():
    """主函数"""
    print("🎯 Fetch Targets & Generate Queue")
    print("=" * 60)
    
    all_targets = []
    enabled_sources_count = 0
    enabled_watchlist_count = 0
    
    # 1. 加载平台源
    print("\n📋 Loading sources...")
    sources = load_sources()
    if sources:
        enabled = filter_enabled_sources(sources)
        enabled_sources_count = len(enabled)
        print(f"   Total sources: {len(sources)}")
        print(f"   Enabled: {enabled_sources_count}")
        
        for source in enabled:
            all_targets.append(normalize_source_target(source))
    else:
        print("   No sources configured")
    
    # 2. 加载 watchlist
    print("\n📋 Loading watchlist...")
    watchlist = load_watchlist()
    if watchlist:
        enabled = filter_enabled_watchlist(watchlist)
        enabled_watchlist_count = len(enabled)
        print(f"   Total watchlist items: {len(watchlist)}")
        print(f"   Enabled: {enabled_watchlist_count}")
        
        for item in enabled:
            all_targets.append(normalize_watchlist_target(item))
    else:
        print("   No watchlist configured")
        print("   Copy configs/watchlist.example.json to configs/watchlist.json")
    
    # 3. 生成队列
    if not all_targets:
        print("\n⚠️  No targets found")
        print("   Please configure sources or watchlist")
        return 1
    
    print(f"\n🔄 Generating target queue ({len(all_targets)} targets)...")
    output_path, total, protocol_types, sources = generate_target_queue(all_targets)
    
    print(f"\n💾 Queue saved: {output_path}")
    
    # 4. 打印摘要
    print_summary(total, enabled_sources_count, enabled_watchlist_count, protocol_types, sources)
    
    print("\n" + "=" * 60)
    print("📌 Next steps:")
    print("   1. View queue: cat data/incoming/targets_queue_*.json")
    print("   2. Get next target: python3 scripts/next_target.py")
    print("   3. Clone: python3 scripts/clone_repo.py --url <repo> --dir data/repos/<project> --execute")
    
    return 0


if __name__ == "__main__":
    exit(main())
