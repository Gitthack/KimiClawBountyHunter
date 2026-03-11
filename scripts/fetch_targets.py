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


def load_compatibility_registry(config_path="configs/compatibility_registry.json"):
    """从 compatibility_registry.json 加载兼容性注册表"""
    config = load_json_config(config_path)
    if not config:
        return {}
    # 构建 project -> compatibility 的查找字典
    registry = {}
    for entry in config.get("compatibility_registry", []):
        project = entry.get("project")
        if project:
            registry[project] = entry
    return registry


def get_compatibility_score(target, compatibility_registry):
    """
    获取兼容性排序分数
    direct > unknown > needs_env > unsupported
    """
    project = target.get("project")
    if not project:
        return 0  # unknown
    
    entry = compatibility_registry.get(project)
    if not entry:
        return 1  # unknown
    
    compatibility = entry.get("compatibility", "unknown")
    scores = {
        "direct": 3,      # 最高优先级
        "unknown": 2,     # 中等优先级（未测试的）
        "needs_env": 1,   # 较低优先级
        "unsupported": 0  # 最低优先级
    }
    return scores.get(compatibility, 1)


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


def normalize_watchlist_target(watchlist_item, compatibility_entry=None):
    """将 watchlist 条目标准化为目标格式"""
    target = {
        "target_id": f"WL-{watchlist_item['project'].upper()}-{datetime.now().strftime('%Y%m%d')}",
        "type": "watchlist",
        "source_name": watchlist_item.get("source", "manual"),
        "source_type": watchlist_item.get("protocol_type", "unknown"),
        "source_url": watchlist_item["repo_url"],
        "priority": watchlist_item.get("priority", "medium"),
        "risk_tier": watchlist_item.get("risk_tier", "medium"),
        "protocol_type": watchlist_item.get("protocol_type", "unknown"),
        "repo_url": watchlist_item["repo_url"],
        "project": watchlist_item["project"],
        "discovered_at": datetime.now().isoformat(),
        "status": watchlist_item.get("last_status", "ready"),
        "last_run_at": watchlist_item.get("last_run_at"),
        "run_count": watchlist_item.get("run_count", 0),
        "last_top_score": watchlist_item.get("last_top_score"),
        "notes": watchlist_item.get("notes", "")
    }
    
    # 添加兼容性信息
    if compatibility_entry:
        target["scan_compatibility"] = compatibility_entry.get("compatibility", "unknown")
        target["preferred_scanner"] = compatibility_entry.get("preferred_scanner", "unknown")
        target["blocker_type"] = compatibility_entry.get("blocker_type")
        target["blocker_detail"] = compatibility_entry.get("blocker_detail")
    else:
        # 使用 watchlist 中的值，或默认为 unknown
        target["scan_compatibility"] = watchlist_item.get("scan_compatibility", "unknown")
        target["preferred_scanner"] = watchlist_item.get("preferred_scanner", "unknown")
    
    return target


def priority_value(priority_str):
    """将优先级字符串转为数值（用于排序）"""
    priority_map = {
        "critical": 4,
        "high": 3,
        "medium": 2,
        "low": 1
    }
    return priority_map.get(priority_str.lower(), 0)


def risk_tier_value(risk_tier_str):
    """将风险等级字符串转为数值"""
    risk_map = {
        "high": 3,
        "medium": 2,
        "low": 1
    }
    return risk_map.get(risk_tier_str.lower(), 0)


def hours_since_last_run(target):
    """计算距离上次运行的小时数，未运行过返回 None"""
    last_run = target.get("last_run_at")
    if not last_run:
        return None
    try:
        last = datetime.fromisoformat(last_run.replace('Z', '+00:00'))
        now = datetime.now().replace(tzinfo=last.tzinfo)
        hours = (now - last).total_seconds() / 3600
        return hours
    except:
        return None


def calculate_queue_score(target, compatibility_registry=None):
    """
    计算队列排序分数
    综合考虑：compatibility, priority, risk_tier, 最近是否运行过
    """
    # 兼容性分数 (最高权重)
    compat_score = get_compatibility_score(target, compatibility_registry or {}) * 100
    
    # 基础分数：priority * 10 + risk_tier * 5
    base_score = priority_value(target.get("priority", "medium")) * 10
    base_score += risk_tier_value(target.get("risk_tier", "medium")) * 5
    
    # 检查最近是否运行过
    hours = hours_since_last_run(target)
    if hours is not None:
        if hours < 24:
            # 24 小时内运行过，大幅降权
            base_score -= 50
        elif hours < 72:
            # 72 小时内运行过，小幅降权
            base_score -= 20
    
    # 从未运行过的项目，给予小幅加分
    if hours is None and target.get("run_count", 0) == 0:
        base_score += 5
    
    return compat_score + base_score


def generate_target_queue(targets, compatibility_registry, output_dir="data/incoming"):
    """生成标准化目标队列"""
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # 使用综合评分排序（兼容性优先）
    targets.sort(key=lambda t: calculate_queue_score(t, compatibility_registry), reverse=True)
    
    filename = f"targets_queue_{datetime.now().strftime('%Y-%m-%d')}.json"
    output_path = os.path.join(output_dir, filename)
    
    # 统计信息
    protocol_types = {}
    sources = {}
    risk_tiers = {}
    compat_stats = {"direct": 0, "needs_env": 0, "unsupported": 0, "unknown": 0}
    recency = {"never_run": 0, "within_24h": 0, "within_72h": 0, "older": 0}
    
    for t in targets:
        pt = t.get("protocol_type", "unknown")
        protocol_types[pt] = protocol_types.get(pt, 0) + 1
        
        src = t.get("source_name", "unknown")
        sources[src] = sources.get(src, 0) + 1
        
        rt = t.get("risk_tier", "medium")
        risk_tiers[rt] = risk_tiers.get(rt, 0) + 1
        
        compat = t.get("scan_compatibility", "unknown")
        compat_stats[compat] = compat_stats.get(compat, 0) + 1
        
        hours = hours_since_last_run(t)
        if hours is None:
            recency["never_run"] += 1
        elif hours < 24:
            recency["within_24h"] += 1
        elif hours < 72:
            recency["within_72h"] += 1
        else:
            recency["older"] += 1
    
    output_data = {
        "generated_at": datetime.now().isoformat(),
        "total_targets": len(targets),
        "stats": {
            "by_protocol_type": protocol_types,
            "by_source": sources,
            "by_risk_tier": risk_tiers,
            "by_compatibility": compat_stats,
            "by_recency": recency
        },
        "targets": targets
    }
    
    with open(output_path, "w") as f:
        json.dump(output_data, f, indent=2)
    
    return output_path, len(targets), protocol_types, sources, risk_tiers, compat_stats, recency


def print_summary(total, enabled_sources, enabled_watchlist, protocol_types, sources, risk_tiers, compat_stats, recency):
    """打印摘要"""
    print("\n" + "=" * 60)
    print("📊 Target Queue Summary")
    print("=" * 60)
    print(f"   Total targets: {total}")
    print(f"   From sources: {enabled_sources}")
    print(f"   From watchlist: {enabled_watchlist}")
    print()
    print("   By Compatibility:")
    print(f"      ✅ direct: {compat_stats.get('direct', 0)} (ready to scan)")
    print(f"      ⚠️  needs_env: {compat_stats.get('needs_env', 0)} (requires setup)")
    print(f"      ❌ unsupported: {compat_stats.get('unsupported', 0)} (skip)")
    print(f"      ❓ unknown: {compat_stats.get('unknown', 0)} (not tested)")
    print()
    print("   By Protocol Type:")
    for pt, count in sorted(protocol_types.items(), key=lambda x: x[1], reverse=True):
        print(f"      {pt}: {count}")
    print()
    print("   By Risk Tier:")
    for rt, count in sorted(risk_tiers.items(), key=lambda x: x[1], reverse=True):
        print(f"      {rt}: {count}")
    print()
    print("   By Recency:")
    print(f"      Never run: {recency['never_run']}")
    print(f"      Within 24h: {recency['within_24h']} (deprioritized)")
    print(f"      Within 72h: {recency['within_72h']} (slightly deprioritized)")
    print(f"      Older: {recency['older']}")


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
    
    # 2. 加载 watchlist 和兼容性注册表
    print("\n📋 Loading watchlist...")
    watchlist = load_watchlist()
    
    print("📋 Loading compatibility registry...")
    compatibility_registry = load_compatibility_registry()
    print(f"   Loaded {len(compatibility_registry)} compatibility entries")
    
    if watchlist:
        enabled = filter_enabled_watchlist(watchlist)
        enabled_watchlist_count = len(enabled)
        print(f"   Total watchlist items: {len(watchlist)}")
        print(f"   Enabled: {enabled_watchlist_count}")
        
        for item in enabled:
            # 查找兼容性信息
            compat_entry = compatibility_registry.get(item.get("project"))
            all_targets.append(normalize_watchlist_target(item, compat_entry))
    else:
        print("   No watchlist configured")
        print("   Copy configs/watchlist.example.json to configs/watchlist.json")
    
    # 3. 生成队列
    if not all_targets:
        print("\n⚠️  No targets found")
        print("   Please configure sources or watchlist")
        return 1
    
    print(f"\n🔄 Generating target queue ({len(all_targets)} targets)...")
    output_path, total, protocol_types, sources, risk_tiers, compat_stats, recency = generate_target_queue(all_targets, compatibility_registry)
    
    print(f"\n💾 Queue saved: {output_path}")
    
    # 4. 打印摘要
    print_summary(total, enabled_sources_count, enabled_watchlist_count, protocol_types, sources, risk_tiers, compat_stats, recency)
    
    print("\n" + "=" * 60)
    print("📌 Next steps:")
    print("   1. View queue: cat data/incoming/targets_queue_*.json")
    print("   2. Get next target: python3 scripts/next_target.py")
    print("   3. Clone: python3 scripts/clone_repo.py --url <repo> --dir data/repos/<project> --execute")
    
    return 0


if __name__ == "__main__":
    exit(main())
