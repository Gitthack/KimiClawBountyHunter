#!/usr/bin/env python3
"""
run_scan.py
运行真实 Slither 扫描器，将结果保存到 data/incoming/。

本阶段仅支持 Slither，若未安装会给出明确安装提示。
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="Run Slither scanner on a repo")
    parser.add_argument("--project", "-p", required=True, help="Project name")
    parser.add_argument("--repo-dir", "-r", required=True, help="Path to repo directory")
    parser.add_argument("--config", "-c", default="configs/scanner.json", help="Scanner config path")
    parser.add_argument("--output", "-o", help="Custom output path (optional)")
    parser.add_argument("--timeout", "-t", type=int, default=300, help="Scan timeout in seconds (default: 300)")
    return parser.parse_args()


def check_slither_installed():
    """检查 Slither 是否已安装"""
    try:
        result = subprocess.run(
            ["slither", "--version"],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            version = result.stdout.strip() or result.stderr.strip()
            return True, version
        return False, None
    except FileNotFoundError:
        return False, None
    except subprocess.TimeoutExpired:
        return False, None
    except Exception as e:
        return False, str(e)


def print_install_instructions():
    """打印 Slither 安装指南"""
    print("\n" + "=" * 60)
    print("❌ Slither not found")
    print("=" * 60)
    print("\nSlither 是一个 Solidity 静态分析工具，需要先安装。")
    print("\n📋 安装步骤：")
    print()
    print("1. 安装 Python 依赖（若未安装）：")
    print("   pip3 install slither-analyzer")
    print()
    print("2. 或使用 pipx（推荐，隔离环境）：")
    print("   pip3 install pipx")
    print("   pipx install slither-analyzer")
    print()
    print("3. 验证安装：")
    print("   slither --version")
    print()
    print("4. 如需 Solidity 编译器支持：")
    print("   pip3 install solc-select")
    print("   solc-select install 0.8.19")
    print("   solc-select use 0.8.19")
    print()
    print("📖 完整文档：https://github.com/crytic/slither")
    print("=" * 60)


def load_scanner_config(config_path):
    """加载扫描器配置"""
    if not os.path.exists(config_path):
        # 尝试使用 example 配置
        example_path = config_path.replace(".json", ".example.json")
        if os.path.exists(example_path):
            print(f"⚠️  Config not found: {config_path}")
            print(f"   Using example config: {example_path}")
            config_path = example_path
        else:
            print(f"❌ Config not found: {config_path}")
            return None
    
    with open(config_path, "r") as f:
        return json.load(f)


def get_slither_config(config):
    """从配置中提取 Slither 配置"""
    scanners = config.get("scanners", [])
    for scanner in scanners:
        if scanner.get("scanner_name") == "slither" and scanner.get("enabled", False):
            return scanner
    return None


def build_command(scanner_config, repo_dir, output_path):
    """构建 Slither 命令"""
    template = scanner_config.get("command_template", "slither {repo_dir} --json {output_path}")
    
    # 替换变量
    cmd = template.replace("{repo_dir}", repo_dir).replace("{output_path}", output_path)
    
    return cmd


def run_slither(cmd, timeout=300):
    """执行 Slither 扫描"""
    print(f"\n🔧 Executing: {cmd}")
    print("-" * 60)
    
    try:
        result = subprocess.run(
            cmd.split(),
            capture_output=True,
            text=True,
            timeout=timeout
        )
        
        # Slither 返回 0 或有发现时返回非 0 都是正常的
        # 关键看是否生成了输出文件
        return result.returncode, result.stdout, result.stderr
        
    except subprocess.TimeoutExpired:
        return -1, "", f"Timeout after {timeout} seconds"
    except Exception as e:
        return -1, "", str(e)


def verify_output(output_path):
    """验证输出文件"""
    if not os.path.exists(output_path):
        return False, "Output file not created"
    
    if os.path.getsize(output_path) == 0:
        return False, "Output file is empty"
    
    # 验证 JSON 格式
    try:
        with open(output_path, "r") as f:
            data = json.load(f)
        return True, f"Valid JSON with {len(data.get('results', []))} results"
    except json.JSONDecodeError as e:
        return False, f"Invalid JSON: {e}"
    except Exception as e:
        return False, f"Error reading output: {e}"


def main():
    """主函数"""
    args = parse_args()
    
    print("🔬 Run Scanner (Slither)")
    print("=" * 60)
    
    # 1. 检查 repo 目录
    if not os.path.exists(args.repo_dir):
        print(f"❌ Repo directory not found: {args.repo_dir}")
        print(f"   Run clone first:")
        print(f"   python3 scripts/clone_repo.py --url <URL> --dir {args.repo_dir} --execute")
        return 1
    
    if not os.path.isdir(args.repo_dir):
        print(f"❌ Not a directory: {args.repo_dir}")
        return 1
    
    print(f"📁 Repo: {args.repo_dir}")
    print(f"📦 Project: {args.project}")
    
    # 2. 检查 Slither 是否安装
    print("\n🔍 Checking Slither installation...")
    installed, version = check_slither_installed()
    
    if not installed:
        print_install_instructions()
        return 1
    
    print(f"✅ Slither found: {version}")
    
    # 3. 加载配置
    config = load_scanner_config(args.config)
    if not config:
        return 1
    
    scanner_config = get_slither_config(config)
    if not scanner_config:
        print("❌ Slither not enabled in config")
        print("   Edit configs/scanner.json and set enabled: true")
        return 1
    
    # 4. 准备输出路径
    if args.output:
        output_path = args.output
    else:
        output_template = scanner_config.get("output_path", "data/incoming/{project}_slither.json")
        output_path = output_template.replace("{project}", args.project)
    
    # 确保目录存在
    Path(os.path.dirname(output_path)).mkdir(parents=True, exist_ok=True)
    
    print(f"📄 Output: {output_path}")
    
    # 5. 构建并执行命令
    cmd = build_command(scanner_config, args.repo_dir, output_path)
    returncode, stdout, stderr = run_slither(cmd, args.timeout)
    
    # 6. 处理结果
    print()
    if returncode == 0:
        print("✅ Scan completed successfully")
    elif returncode == 255:
        # Slither 常用 255 表示有发现
        print("✅ Scan completed (findings detected)")
    elif returncode == -1:
        print(f"❌ Scan timeout (>{args.timeout}s)")
        print(f"   stderr: {stderr[:200]}")
        return 1
    else:
        print(f"⚠️  Scan exited with code {returncode}")
        if stderr:
            print(f"   stderr: {stderr[:500]}")
    
    # 7. 验证输出
    print("\n📊 Verifying output...")
    valid, message = verify_output(output_path)
    
    if valid:
        print(f"✅ {message}")
        print()
        print("=" * 60)
        print("🎉 Scan complete!")
        print("=" * 60)
        print(f"\n📁 Output saved: {output_path}")
        print()
        print("📌 Next steps:")
        print(f"   1. Ingest: python3 scripts/ingest_scan.py --input {output_path} --project {args.project}")
        print(f"   2. Triage: python3 scripts/triage_findings.py --project {args.project}")
        print(f"   3. Alert:  python3 scripts/format_alert.py --project {args.project}")
        print(f"   4. Send:   python3 scripts/send_telegram.py")
        return 0
    else:
        print(f"❌ {message}")
        if os.path.exists(output_path):
            # 尝试读取原始内容帮助调试
            try:
                with open(output_path, "r") as f:
                    content = f.read()[:500]
                print(f"   Raw output: {content}...")
            except:
                pass
        return 1


if __name__ == "__main__":
    exit(main())
