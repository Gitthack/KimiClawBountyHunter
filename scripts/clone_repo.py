#!/usr/bin/env python3
"""
clone_repo.py
接收 repo URL 和目标目录，准备克隆。

暂不执行真实克隆，只做结构预留。
"""

import argparse
import os
from pathlib import Path


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Clone a bounty target repo")
    parser.add_argument("--url", required=True, help="GitHub repo URL")
    parser.add_argument("--dir", required=True, help="Target directory")
    parser.add_argument("--dry-run", action="store_true", help="Print only, don't clone")
    return parser.parse_args()


def validate_url(url):
    """验证 URL 格式"""
    if not url.startswith(("https://github.com/", "git@github.com:")):
        print(f"⚠️  URL may not be a GitHub repo: {url}")
        return False
    return True


def prepare_directory(target_dir):
    """准备目标目录"""
    path = Path(target_dir)
    
    if path.exists():
        print(f"⚠️  Directory already exists: {target_dir}")
        return False
    
    path.mkdir(parents=True, exist_ok=True)
    print(f"📁 Created directory: {target_dir}")
    return True


def simulate_clone(repo_url, target_dir):
    """模拟克隆过程（预留）"""
    print(f"\n🔧 Clone Configuration:")
    print(f"   URL: {repo_url}")
    print(f"   Target: {target_dir}")
    
    # 预留：实际克隆命令
    # import subprocess
    # subprocess.run(["git", "clone", repo_url, target_dir], check=True)
    
    print(f"\n⏳ [DRY RUN] Clone not executed")
    print(f"   To actually clone, run:")
    print(f"   git clone {repo_url} {target_dir}")
    
    return True


def save_metadata(target_dir, repo_url):
    """保存 repo 元数据"""
    meta_path = os.path.join(target_dir, ".repo_meta.json")
    
    import json
    from datetime import datetime
    
    metadata = {
        "source_url": repo_url,
        "cloned_at": datetime.now().isoformat(),
        "status": "pending"
    }
    
    with open(meta_path, "w") as f:
        json.dump(metadata, f, indent=2)
    
    print(f"💾 Metadata saved: {meta_path}")


def main():
    """主函数"""
    args = parse_args()
    
    print("📦 Clone Repo")
    print("-" * 40)
    
    # 1. 验证 URL
    if not validate_url(args.url):
        return 1
    
    print(f"🔗 Repo URL: {args.url}")
    
    # 2. 准备目录
    if not prepare_directory(args.dir):
        return 1
    
    # 3. 模拟克隆
    if simulate_clone(args.url, args.dir):
        save_metadata(args.dir, args.url)
    
    print("-" * 40)
    print("✅ Ready for next step: ingest_scan.py")
    
    return 0


if __name__ == "__main__":
    exit(main())
