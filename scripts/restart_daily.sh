#!/bin/bash
#
# restart_daily.sh - Phase 17.2: Three-Command Ops Mode
# 今天流程失败后，一键重启
#
# Usage: ./scripts/restart_daily.sh
#        make restart
#

set -e

WORKSPACE="/root/.openclaw/workspace"
LOGS_DIR="$WORKSPACE/logs"
DATA_DIR="$WORKSPACE/data"
HEALTH_DIR="$DATA_DIR/health"
DATE=$(date +%Y-%m-%d)
DATE_STRIPPED=${DATE//-/}
DATETIME=$(date '+%Y-%m-%d %H:%M:%S')

# 日志文件
LOG_FILE="$LOGS_DIR/restart_daily_${DATE}.log"

# 确保目录存在
mkdir -p "$LOGS_DIR"
mkdir -p "$HEALTH_DIR"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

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
    echo -e "${CYAN}[RESTART STEP $1]${NC} $2" | tee -a "$LOG_FILE"
}

# 初始化日志
echo "══════════════════════════════════════════════════════════" > "$LOG_FILE"
echo "  RESTART DAILY - $DATETIME" >> "$LOG_FILE"
echo "══════════════════════════════════════════════════════════" >> "$LOG_FILE"
echo "" >> "$LOG_FILE"

cd "$WORKSPACE"

log_info "🔄 启动今日 Bounty Radar 重启流程..."
echo ""

# ═══════════════════════════════════════════════════════════
# STEP 1: 运行状态检查，确定失败点
# ═══════════════════════════════════════════════════════════
log_step "1" "分析当前状态，确定重启点..."

RESTART_FROM="select"  # 默认从 select_daily_targets 开始
RESTART_REASON="无法确定失败点，默认从目标选择重新开始"

# 检查各阶段状态
if [ ! -f "$DATA_DIR/incoming/bounty_repos_${DATE_STRIPPED}.json" ]; then
    RESTART_FROM="discover"
    RESTART_REASON="赏金发现文件不存在，从头开始"
elif [ ! -f "$DATA_DIR/incoming/daily_targets_${DATE_STRIPPED}.json" ]; then
    RESTART_FROM="select"
    RESTART_REASON="每日目标文件不存在，从目标选择开始"
elif [ ! -f "$DATA_DIR/incoming/daily_report_${DATE_STRIPPED}.json" ]; then
    RESTART_FROM="pipeline"
    RESTART_REASON="每日报告不存在，从流水线重新开始"
else
    # 检查 triage/cases
    LATEST_CASES=$(ls -t $DATA_DIR/cases/*_cases_*.json 2>/dev/null | head -1)
    if [ -z "$LATEST_CASES" ]; then
        RESTART_FROM="pipeline"
        RESTART_REASON="Cases 未生成，从流水线重新开始"
    fi
fi

log_warn "检测到: $RESTART_REASON"
log_info "重启点: $RESTART_FROM"
echo ""

# ═══════════════════════════════════════════════════════════
# STEP 2: 清理损坏或空文件（不删除有效输出）
# ═══════════════════════════════════════════════════════════
log_step "2" "清理损坏文件..."

# 只清理空文件或明显损坏的文件
if [ -f "$DATA_DIR/incoming/bounty_repos_${DATE_STRIPPED}.json" ]; then
    if [ ! -s "$DATA_DIR/incoming/bounty_repos_${DATE_STRIPPED}.json" ]; then
        log_warn "移除空文件: bounty_repos_${DATE_STRIPPED}.json"
        rm -f "$DATA_DIR/incoming/bounty_repos_${DATE_STRIPPED}.json"
    fi
fi

if [ -f "$DATA_DIR/incoming/daily_targets_${DATE_STRIPPED}.json" ]; then
    if [ ! -s "$DATA_DIR/incoming/daily_targets_${DATE_STRIPPED}.json" ]; then
        log_warn "移除空文件: daily_targets_${DATE_STRIPPED}.json"
        rm -f "$DATA_DIR/incoming/daily_targets_${DATE_STRIPPED}.json"
    fi
fi

log_success "✓ 清理完成"
echo ""

# ═══════════════════════════════════════════════════════════
# STEP 3: 从失败点重新执行
# ═══════════════════════════════════════════════════════════

case "$RESTART_FROM" in
    "discover")
        log_step "3" "从赏金发现开始重新执行..."
        if python3 scripts/discover_bounties.py --source all >> "$LOG_FILE" 2>&1; then
            log_success "✓ 赏金发现完成"
        else
            log_error "✗ 赏金发现失败"
            exit 1
        fi
        # 继续执行后续步骤（无 break，fall through）
        ;&
    "select")
        log_step "3" "从目标选择开始重新执行..."
        if python3 scripts/verify_bounty_scope.py >> "$LOG_FILE" 2>&1; then
            log_success "✓ 范围验证完成"
        fi
        
        if python3 scripts/select_daily_targets.py --top 3 >> "$LOG_FILE" 2>&1; then
            log_success "✓ 目标选择完成"
        else
            log_error "✗ 目标选择失败"
            exit 1
        fi
        
        if python3 scripts/approve_daily_targets.py >> "$LOG_FILE" 2>&1; then
            log_success "✓ 目标审批完成"
        fi
        ;&
    "pipeline")
        log_step "3" "从流水线重新开始执行..."
        if python3 scripts/run_daily_pipeline.py --max-targets 3 --notify >> "$LOG_FILE" 2>&1; then
            log_success "✓ 流水线执行完成"
        else
            log_error "✗ 流水线执行失败"
            exit 1
        fi
        
        if python3 scripts/generate_daily_summary.py >> "$LOG_FILE" 2>&1; then
            log_success "✓ 每日报告生成完成"
        fi
        
        log_step "4" "发送 Telegram 通知..."
        if python3 scripts/send_telegram.py --yes >> "$LOG_FILE" 2>&1; then
            log_success "✓ Telegram 通知已发送"
        else
            log_warn "  Telegram 发送失败（非致命）"
        fi
        ;;
esac

# ═══════════════════════════════════════════════════════════
# STEP 4: 完成更新
# ═══════════════════════════════════════════════════════════
echo ""
echo "══════════════════════════════════════════════════════════" | tee -a "$LOG_FILE"
echo "  ✅ RESTART DAILY COMPLETED SUCCESSFULLY" | tee -a "$LOG_FILE"
echo "  Time: $(date '+%Y-%m-%d %H:%M:%S')" | tee -a "$LOG_FILE"
echo "  Restarted from: $RESTART_FROM" | tee -a "$LOG_FILE"
echo "══════════════════════════════════════════════════════════" | tee -a "$LOG_FILE"

# 更新 last_success.json
cat > "$HEALTH_DIR/last_success.json" << EOF
{
  "last_run": "${DATE}",
  "last_run_datetime": "$(date -Iseconds)",
  "status": "success",
  "log_file": "logs/restart_daily_${DATE}.log",
  "restarted_from": "${RESTART_FROM}",
  "restart_reason": "${RESTART_REASON}"
}
EOF

log_success "✓ 健康状态已更新"
echo ""
log_info "📋 完整日志: $LOG_FILE"
echo ""
echo -e "${GREEN}🎯 今日 Bounty Radar 重启完成！${NC}"
echo ""

# 显示当前状态
log_info "当前系统状态:"
./scripts/status_daily.sh 2>/dev/null || true
