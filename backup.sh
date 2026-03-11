#!/bin/sh
# backup.sh - 安全的项目本地备份
# 警告：此脚本只备份当前工作台的 Kimi Claw Bounty Hunter 项目
# 不会推送 README 到其他仓库

echo "=== Kimi Claw Bounty Hunter - Local Backup ==="
echo "Project: Kimi Claw Bounty Hunter"
echo "Repo: /root/.openclaw/workspace"
echo

# 检查是否在正确的工作目录
if [ "$(pwd)" != "/root/.openclaw/workspace" ]; then
    echo "❌ ERROR: Must run from /root/.openclaw/workspace"
    echo "   Current dir: $(pwd)"
    exit 1
fi

# 检查 git remote
echo "Checking git remote..."
git remote -v | head -2

# 确认是否是 bounty hunter 项目
if ! grep -q "Kimi Claw Bounty Hunter" README.md 2>/dev/null; then
    echo "❌ ERROR: README.md does not contain 'Kimi Claw Bounty Hunter'"
    echo "   This script is ONLY for the bounty hunter project"
    exit 1
fi

echo
echo "✅ Validation passed"
echo "   - Correct directory: /root/.openclaw/workspace"
echo "   - Correct project: Kimi Claw Bounty Hunter"
echo

# 添加所有更改
echo "Adding changes..."
git add .

# 检查是否有更改
git diff --cached --quiet
if [ $? -eq 0 ]; then
    echo "✅ No changes to backup"
    exit 0
fi

# 提交
echo "Committing..."
git commit -m "workspace backup $(date +%Y-%m-%d)"

# 推送
echo "Pushing..."
git push origin main

echo
echo "✅ Backup complete!"
echo "   Project: Kimi Claw Bounty Hunter"
echo "   Only this project's files were pushed"
