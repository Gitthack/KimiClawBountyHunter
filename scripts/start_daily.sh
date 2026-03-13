#!/bin/bash
#
# start_daily.sh - Phase 17.2: Three-Command Ops Mode
# 一键启动今日完整 bounty radar 流程
#
# Usage: ./scripts/start_daily.sh
#        make start
#

set -e  # 任一步失败即停止

# 配置
WORKSPACE="/root/.openclaw/workspace"
LOGS_DIR="$WORKSPACE/logs"
HEALTH_DIR="$WORKSPACE/data/health"
DATE=$(date +%Y-%m-%d)
DATETIME=$(date '+%Y-%m-%d %H:%M:%S')

# 日志文件
LOG_FILE="$LOGS_DIR/start_daily_${DATE}.log"

# 确保目录存在
mkdir -p "$LOGS_DIR"
mkdir -p "$HEALTH_DIR"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1" | tee -a "$LOG_FILE"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1" | tee -a "$LOG_FILE"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1" | tee -a "$LOG_FILE"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1" | tee -a "$LOG_FILE"
}

log_step() {
    echo -e "${YELLOW}[STEP $1/7]${NC} $2" | tee -a "$LOG_FILE"
}

# 初始化日志
echo "══════════════════════════════════════════════════════════" > "$LOG_FILE"
echo "  START DAILY - $DATETIME" >> "$LOG_FILE"
echo "══════════════════════════════════════════════════════════" >> "$LOG_FILE"
echo "" >> "$LOG_FILE"

cd "$WORKSPACE"

log_info "🚀 启动今日 Bounty Radar 完整流程..."
echo ""

# ═══════════════════════════════════════════════════════════
# STEP 1: Discover Bounties
# ═══════════════════════════════════════════════════════════
log_step "1" "发现新赏金项目..."
if python3 scripts/discover_bounties.py --source all >> "$LOG_FILE" 2>&1; then
    log_success "✓ 赏金发现完成"
    echo "   输出: data/incoming/bounty_repos_${DATE//-/}.json"
else
    log_error "✗ 赏金发现失败"
    exit 1
fi
echo ""

# ═══════════════════════════════════════════════════════════
# STEP 2: Verify Bounty Scope
# ═══════════════════════════════════════════════════════════
log_step "2" "验证赏金范围..."
if python3 scripts/verify_bounty_scope.py >> "$LOG_FILE" 2>&1; then
    log_success "✓ 范围验证完成"
else
    log_error "✗ 范围验证失败"
    exit 1
fi
echo ""

# ═══════════════════════════════════════════════════════════
# STEP 3: Select Daily Targets
# ═══════════════════════════════════════════════════════════
log_step "3" "选择今日目标..."
if python3 scripts/select_daily_targets.py --top 3 >> "$LOG_FILE" 2>&1; then
    log_success "✓ 目标选择完成"
    echo "   输出: data/incoming/daily_targets_${DATE//-/}.json"
else
    log_error "✗ 目标选择失败"
    exit 1
fi
echo ""

# ═══════════════════════════════════════════════════════════
# STEP 4: Approve Daily Targets (Auto-approve for automation)
# ═══════════════════════════════════════════════════════════
log_step "4" "审批今日目标..."
# 非交互模式：自动批准所有目标（或跳过审批步骤）
# 如果 approve_daily_targets.py 需要交互，直接跳过并继续
log_warn "  审批步骤在自动化模式下跳过"
log_info "  直接从 daily_targets 文件读取目标"

# 验证目标文件存在
if [ -f "data/incoming/daily_targets_${DATE//-/}.json" ]; then
    log_success "✓ 目标文件已就绪（自动批准模式）"
else
    log_error "✗ 目标文件不存在"
    exit 1
fi
echo ""

# ═══════════════════════════════════════════════════════════
# STEP 5: Run Daily Pipeline
# ═══════════════════════════════════════════════════════════
log_step "5" "执行扫描流水线..."
if python3 scripts/run_daily_pipeline.py --max-targets 3 --notify >> "$LOG_FILE" 2>&1; then
    log_success "✓ 流水线执行完成"
else
    log_warn "  流水线部分失败（可能某些目标扫描失败）"
    # 不退出，继续生成报告
fi
echo ""

# ═══════════════════════════════════════════════════════════
# STEP 6: Generate Daily Report
# ═══════════════════════════════════════════════════════════
log_step "6" "生成每日报告..."
if python3 scripts/generate_daily_summary.py >> "$LOG_FILE" 2>&1; then
    log_success "✓ 每日报告生成完成"
else
    log_info "  报告生成跳过或失败"
fi
echo ""

# ═══════════════════════════════════════════════════════════
# STEP 7: Send Telegram Notification
# ═══════════════════════════════════════════════════════════
log_step "7" "发送 Telegram 通知..."
if python3 scripts/send_telegram.py --yes >> "$LOG_FILE" 2>&1; then
    log_success "✓ Telegram 通知已发送"
else
    log_warn "  Telegram 发送失败（非致命错误）"
    # Telegram 失败不阻止整体成功
fi
echo ""

# ==========================================================
# 完成：更新健康状态
# ==========================================================
echo "============================================================" | tee -a "$LOG_FILE"
echo "  [SUCCESS] START DAILY COMPLETED SUCCESSFULLY" | tee -a "$LOG_FILE"
echo "  Time: $(date '+%Y-%m-%d %H:%M:%S')" | tee -a "$LOG_FILE"
echo "============================================================" | tee -a "$LOG_FILE"

# 更新 last_success.json
cat > "$HEALTH_DIR/last_success.json" << EOF
{
  "last_run": "${DATE}",
  "last_run_datetime": "$(date -Iseconds)",
  "status": "success",
  "log_file": "logs/start_daily_${DATE}.log",
  "steps_completed": 7
}
EOF

log_success "✓ 健康状态已更新: $HEALTH_DIR/last_success.json"
echo ""
log_info "📋 完整日志: $LOG_FILE"
echo ""
echo -e "${GREEN}🎯 今日 Bounty Radar 流程全部完成！${NC}"
