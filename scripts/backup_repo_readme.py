#!/usr/bin/env python3
"""
backup_repo_readme.py
README 备份脚本 - 路径隔离版本

确保每个项目只读取并保存它自己的 README，不误读工作台仓库的 README。

用法：
  python3 scripts/backup_repo_readme.py --project synthetix --repo-dir data/repos/synthetix
  python3 scripts/backup_repo_readme.py --project uniswap --repo-url https://github.com/Uniswap/v3-core
"""

import argparse
import json
import os
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse


# 当前工作台的根目录（用于安全校验）
WORKSPACE_ROOT = "/root/.openclaw/workspace"
WORKSPACE_README = os.path.join(WORKSPACE_ROOT, "README.md")


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Backup repo README with path isolation")
    parser.add_argument("--project", "-p", required=True, help="Project name (required)")
    parser.add_argument("--repo-dir", "-d", help="Local repo directory")
    parser.add_argument("--repo-url", "-u", help="Repo URL (for deriving raw README path)")
    parser.add_argument("--output-dir", "-o", default="data/readmes", help="Output directory")
    return parser.parse_args()


def validate_inputs(project, repo_dir, repo_url):
    """验证输入参数"""
    # 检查 project 名
    if not project or not project.strip():
        raise ValueError("Project name cannot be empty")
    
    # 检查是否至少提供了 repo_dir 或 repo_url
    if not repo_dir and not repo_url:
        raise ValueError("Must provide either --repo-dir or --repo-url")
    
    # 如果提供了 repo_dir，检查是否存在
    if repo_dir and not os.path.exists(repo_dir):
        raise FileNotFoundError(f"Repo directory does not exist: {repo_dir}")
    
    return True


def find_readme_in_dir(directory):
    """
    在指定目录中查找 README 文件
    查找顺序：README.md, Readme.md, readme.md, README
    """
    readme_names = ["README.md", "Readme.md", "readme.md", "README"]
    
    for name in readme_names:
        readme_path = os.path.join(directory, name)
        if os.path.isfile(readme_path):
            return readme_path
    
    return None


def is_workspace_readme(path):
    """检查路径是否是工作台的 README"""
    if not path:
        return False
    
    # 标准化路径
    real_path = os.path.realpath(path)
    workspace_readme_real = os.path.realpath(WORKSPACE_README)
    
    return real_path == workspace_readme_real


def is_path_in_workspace_root(path):
    """检查路径是否在工作台根目录下（但不是子目录）"""
    if not path:
        return False
    
    real_path = os.path.realpath(path)
    dir_path = os.path.dirname(real_path)
    workspace_real = os.path.realpath(WORKSPACE_ROOT)
    
    # 如果文件直接在工作台根目录下
    return dir_path == workspace_real


def derive_raw_readme_url(repo_url):
    """
    从 GitHub repo URL 推导 raw README URL
    """
    if not repo_url:
        return None
    
    # 解析 GitHub URL
    parsed = urlparse(repo_url)
    
    if "github.com" not in parsed.netloc:
        return None  # 只支持 GitHub
    
    # 提取 owner/repo
    path_parts = parsed.path.strip("/").split("/")
    if len(path_parts) < 2:
        return None
    
    owner = path_parts[0]
    repo = path_parts[1]
    
    # 尝试多种 raw URL 格式
    raw_urls = [
        f"https://raw.githubusercontent.com/{owner}/{repo}/main/README.md",
        f"https://raw.githubusercontent.com/{owner}/{repo}/master/README.md",
        f"https://raw.githubusercontent.com/{owner}/{repo}/HEAD/README.md",
    ]
    
    return raw_urls


def fetch_remote_readme(urls):
    """尝试从远程 URL 获取 README"""
    try:
        import requests
        
        for url in urls:
            try:
                response = requests.get(url, timeout=30)
                if response.status_code == 200:
                    return response.text, url
            except:
                continue
        
        return None, None
    except ImportError:
        return None, None


def backup_readme(args):
    """执行 README 备份"""
    project = args.project.strip()
    repo_dir = args.repo_dir
    repo_url = args.repo_url
    output_base = args.output_dir
    
    # 1. 验证输入
    validate_inputs(project, repo_dir, repo_url)
    
    # 2. 确定 README 来源
    readme_content = None
    source_path = None
    method = "unknown"
    
    # 尝试 1：从本地 repo_dir 读取
    if repo_dir and os.path.exists(repo_dir):
        readme_path = find_readme_in_dir(repo_dir)
        
        if readme_path:
            # 安全校验：不能是工作台的 README
            if is_workspace_readme(readme_path):
                raise PermissionError(
                    f"REFUSING TO BACKUP WORKSPACE README FOR TARGET REPO\n"
                    f"Project: {project}\n"
                    f"Detected workspace README at: {readme_path}\n"
                    f"This is likely a bug - the repo may not have been cloned correctly."
                )
            
            # 安全校验：不能在工作台根目录
            if is_path_in_workspace_root(readme_path):
                raise PermissionError(
                    f"REFUSING TO BACKUP WORKSPACE README FOR TARGET REPO\n"
                    f"Project: {project}\n"
                    f"Path {readme_path} is in workspace root, not in repo directory."
                )
            
            # 读取文件
            try:
                with open(readme_path, "r", encoding="utf-8") as f:
                    readme_content = f.read()
                source_path = readme_path
                method = "local"
                print(f"   ✅ Found local README: {readme_path}")
            except Exception as e:
                print(f"   ⚠️  Failed to read local README: {e}")
    
    # 尝试 2：从远程获取
    if readme_content is None and repo_url:
        print(f"   🔍 Trying to fetch remote README...")
        raw_urls = derive_raw_readme_url(repo_url)
        
        if raw_urls:
            readme_content, used_url = fetch_remote_readme(raw_urls)
            if readme_content:
                source_path = used_url
                method = "remote"
                print(f"   ✅ Fetched remote README: {used_url}")
    
    # 3. 如果都找不到
    if readme_content is None:
        print(f"   ❌ Could not find README for {project}")
        return {
            "success": False,
            "project": project,
            "repo_url": repo_url,
            "repo_dir": repo_dir,
            "error": "README not found locally or remotely",
            "method": "fallback_none"
        }
    
    # 4. 创建输出目录（项目隔离）
    project_safe_name = re.sub(r'[^a-zA-Z0-9_-]', '_', project)
    project_output_dir = os.path.join(output_base, project_safe_name)
    Path(project_output_dir).mkdir(parents=True, exist_ok=True)
    
    # 5. 生成带时间戳的文件名
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_filename = f"README_{timestamp}.md"
    output_path = os.path.join(project_output_dir, output_filename)
    
    # 6. 保存 README 内容
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(readme_content)
    
    print(f"   💾 Saved to: {output_path}")
    
    # 7. 生成元数据
    metadata = {
        "project": project,
        "repo_url": repo_url,
        "repo_dir": repo_dir,
        "source_path": source_path,
        "backup_path": output_path,
        "backed_up_at": datetime.now().isoformat(),
        "method": method,
        "readme_size": len(readme_content),
        "readme_first_line": readme_content.split('\n')[0][:100] if readme_content else ""
    }
    
    metadata_filename = f"README_{timestamp}.json"
    metadata_path = os.path.join(project_output_dir, metadata_filename)
    
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)
    
    print(f"   📝 Metadata: {metadata_path}")
    
    return {
        "success": True,
        "project": project,
        "backup_path": output_path,
        "metadata_path": metadata_path,
        "method": method
    }


def main():
    """主函数"""
    args = parse_args()
    
    print("=" * 70)
    print("📄 README Backup with Path Isolation")
    print("=" * 70)
    print(f"Project: {args.project}")
    print(f"Repo Dir: {args.repo_dir or 'N/A'}")
    print(f"Repo URL: {args.repo_url or 'N/A'}")
    print()
    
    try:
        result = backup_readme(args)
        
        print("\n" + "=" * 70)
        if result.get("success"):
            print("✅ Backup successful")
            print(f"   Method: {result['method']}")
            print(f"   Path: {result['backup_path']}")
        else:
            print("❌ Backup failed")
            print(f"   Error: {result.get('error', 'Unknown error')}")
        print("=" * 70)
        
        return 0 if result.get("success") else 1
        
    except ValueError as e:
        print(f"\n❌ Validation error: {e}")
        return 1
    except PermissionError as e:
        print(f"\n🚫 Security error:\n{e}")
        return 1
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())
