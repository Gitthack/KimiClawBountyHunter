#!/usr/bin/env python3
"""
clone_repo.py
接收 repo URL 和目标目录，支持真实 Git clone。

默认 dry-run，使用 --execute 执行真实 clone。
"""

import argparse
import json
import os
import subprocess
from datetime import datetime
from pathlib import Path


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Clone a bounty target repo")
    parser.add_argument("--url", required=True, help="GitHub repo URL")
    parser.add_argument("--dir", required=True, help="Target directory")
    parser.add_argument("--execute", action="store_true", help="Execute real git clone (default: dry-run)")
    parser.add_argument("--depth", type=int, default=1, help="Clone depth (default: 1 for shallow)")
    return parser.parse_args()


def validate_url(url):
    """验证 URL 格式"""
    if not url.startswith(("https://github.com/", "git@github.com:")):
        print(f"⚠️  URL may not be a GitHub repo: {url}")
        return False
    return True


def check_git():
    """检查 git 是否可用"""
    try:
        result = subprocess.run(["git", "--version"], capture_output=True, text=True)
        return result.returncode == 0
    except FileNotFoundError:
        return False


def get_repo_info(repo_dir):
    """获取 repo 元数据"""
    info = {}
    
    try:
        # 获取 default branch
        result = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=repo_dir,
            capture_output=True,
            text=True
        )
        info["default_branch"] = result.stdout.strip() if result.returncode == 0 else "unknown"
        
        # 获取 clone 时间
        info["cloned_at"] = datetime.now().isoformat()
        
        # 获取 top-level 目录结构
        top_dirs = []
        for item in os.listdir(repo_dir):
            if item.startswith("."):
                continue
            item_path = os.path.join(repo_dir, item)
            if os.path.isdir(item_path):
                top_dirs.append(item)
        info["top_level_dirs"] = sorted(top_dirs)[:10]  # 最多10个
        
        # 统计文件数
        file_count = 0
        for root, dirs, files in os.walk(repo_dir):
            # 跳过 .git
            dirs[:] = [d for d in dirs if d != ".git"]
            file_count += len(files)
            if file_count > 1000:  # 粗略限制
                break
        info["file_count_approx"] = file_count
        
    except Exception as e:
        print(f"⚠️  Failed to get repo info: {e}")
        info["error"] = str(e)
    
    return info


def execute_clone(repo_url, target_dir, depth=1):
    """执行真实 git clone"""
    try:
        cmd = ["git", "clone", "--depth", str(depth), repo_url, target_dir]
        print(f"   Executing: {' '.join(cmd)}")
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300  # 5分钟超时
        )
        
        if result.returncode == 0:
            print(f"   ✅ Clone successful")
            return True
        else:
            print(f"   ❌ Clone failed:")
            print(f"   stderr: {result.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"   ❌ Clone timeout (5 minutes)")
        return False
    except Exception as e:
        print(f"   ❌ Clone error: {e}")
        return False


def prepare_directory(target_dir):
    """准备目标目录"""
    path = Path(target_dir)
    
    if path.exists():
        # 检查是否为空目录
        if any(path.iterdir()):
            print(f"⚠️  Directory not empty: {target_dir}")
            return False
    else:
        path.mkdir(parents=True, exist_ok=True)
    
    return True


def save_metadata(target_dir, repo_url, repo_info=None):
    """保存 repo 元数据"""
    meta_path = os.path.join(target_dir, ".repo_meta.json")
    
    metadata = {
        "repo_url": repo_url,
        "local_path": os.path.abspath(target_dir),
        "cloned_at": datetime.now().isoformat(),
        "status": "cloned" if repo_info else "pending"
    }
    
    if repo_info:
        metadata.update(repo_info)
    
    with open(meta_path, "w") as f:
        json.dump(metadata, f, indent=2)
    
    print(f"💾 Metadata saved: {meta_path}")
    return meta_path


def main():
    """主函数"""
    args = parse_args()
    
    print("📦 Clone Repo")
    print("-" * 50)
    
    # 1. 验证 URL
    if not validate_url(args.url):
        return 1
    
    print(f"🔗 Repo URL: {args.url}")
    print(f"📁 Target dir: {args.dir}")
    
    # 2. 准备目录
    if not prepare_directory(args.dir):
        return 1
    
    # 3. 执行模式判断
    if args.execute:
        print(f"\n⚠️  EXECUTE MODE - Will perform REAL git clone")
        print("-" * 50)
        
        # 检查 git
        if not check_git():
            print("❌ git not found. Please install git.")
            return 1
        
        # 执行 clone
        success = execute_clone(args.url, args.dir, args.depth)
        
        if success:
            # 获取 repo 信息
            print("\n📊 Analyzing repo...")
            repo_info = get_repo_info(args.dir)
            
            print(f"   Default branch: {repo_info.get('default_branch', 'unknown')}")
            print(f"   Top-level dirs: {', '.join(repo_info.get('top_level_dirs', [])[:5])}")
            print(f"   Approx files: {repo_info.get('file_count_approx', 'unknown')}")
            
            # 保存元数据
            save_metadata(args.dir, args.url, repo_info)
            
            print("\n✅ Clone complete")
        else:
            print("\n❌ Clone failed")
            return 1
    else:
        # Dry-run 模式
        print(f"\n🔧 DRY RUN MODE (no actual clone)")
        print("-" * 50)
        print(f"   Would clone: {args.url}")
        print(f"   To: {args.dir}")
        print(f"   Depth: {args.depth}")
        print()
        print(f"   To execute real clone, run:")
        print(f"   python3 scripts/clone_repo.py --url {args.url} --dir {args.dir} --execute")
        
        # 仍然保存元数据（pending 状态）
        save_metadata(args.dir, args.url)
    
    print("-" * 50)
    print("📌 Next step: Run ingest_scan.py")
    
    return 0


if __name__ == "__main__":
    exit(main())
