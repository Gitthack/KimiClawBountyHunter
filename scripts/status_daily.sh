#!/bin/bash
#
# status_daily.sh - Phase 17.2: Three-Command Ops Mode
# 一键查看今日系统状态
#
# Usage: ./scripts/status_daily.sh
#        make status
#

WORKSPACE="/root/.openclaw/workspace"
LOGS_DIR="$WORKSPACE/logs"
DATA_DIR="$WORKSPACE/data"
HEALTH_DIR="$DATA_DIR/health"
DATE=$(date +%Y-%m-%d)
DATE_STRIPPED=${DATE//-/}

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

# 状态计数器
CHECKS_PASSED=0
CHECKS_TOTAL=0

# 检查函数
check_file() {
    local file=$1
    local name=$2
    CHECKS_TOTAL=$((CHECKS_TOTAL + 1))
    
    if [ -f "$file" ] && [ -s "$file" ]; then
        echo -e "${GREEN}✓${NC} $name"
        echo "   $(ls -lh $file 2>/dev/null | awk '{print $5, $6, $7, $8, $9}')"
        CHECKS_PASSED=$((CHECKS_PASSED + 1))
        return 0
    else
        echo -e "${RED}✗${NC} $name (未找到或为空)"
        return 1
    fi
}

echo ""
echo "══════════════════════════════════════════════════════════"
echo "  📊 BOUNTY RADAR - DAILY STATUS CHECK"
echo "  Date: $DATE"
echo "══════════════════════════════════════════════════════════"
echo ""

# ═══════════════════════════════════════════════════════════
# 1. 检查今日数据文件
# ═══════════════════════════════════════════════════════════
echo -e "${CYAN}📁 今日数据文件检查${NC}"
echo "──────────────────────────────────────────────────────────"

check_file "$DATA_DIR/incoming/bounty_repos_${DATE_STRIPPED}.json" "赏金发现文件"
check_file "$DATA_DIR/incoming/discovery_classified_${DATE_STRIPPED}.json" "分类结果文件"
check_file "$DATA_DIR/incoming/daily_targets_${DATE_STRIPPED}.json" "每日目标文件"
check_file "$DATA_DIR/incoming/approved_targets_${DATE_STRIPPED}.json" "已审批目标"

echo ""

# ═══════════════════════════════════════════════════════════
# 2. 检查 Triage 和 Cases
# ═══════════════════════════════════════════════════════════
echo -e "${CYAN}🔍 Triage & Cases 检查${NC}"
echo "──────────────────────────────────────────────────────────"

# 查找最新的 triage 文件
LATEST_TRIAGE=$(ls -t $DATA_DIR/triage/*_triage_*.json 2>/dev/null | head -1)
LATEST_CASES=$(ls -t $DATA_DIR/cases/*_cases_*.json 2>/dev/null | head -1)

if [ -n "$LATEST_TRIAGE" ]; then
    check_file "$LATEST_TRIAGE" "最新 Triage 文件"
else
    echo -e "${RED}✗${NC} 未找到 Triage 文件"
fi

if [ -n "$LATEST_CASES" ]; then
    check_file "$LATEST_CASES" "最新 Cases 文件"
else
    echo -e "${RED}✗${NC} 未找到 Cases 文件"
fi

echo ""

# ═══════════════════════════════════════════════════════════
# 3. 检查报告和日志
# ═══════════════════════════════════════════════════════════
echo -e "${CYAN}📄 报告与日志检查${NC}"
echo "──────────────────────────────────────────────────────────"

check_file "$DATA_DIR/incoming/daily_report_${DATE_STRIPPED}.json" "每日报告"
check_file "$LOGS_DIR/daily_run_${DATE}.log" "今日运行日志"
check_file "$LOGS_DIR/start_daily_${DATE}.log" "Start Daily 日志"

echo ""

# ═══════════════════════════════════════════════════════════
# 4. 检查健康状态
# ═══════════════════════════════════════════════════════════
echo -e "${CYAN}💓 健康状态检查${NC}"
echo "──────────────────────────────────────────────────────────"

if [ -f "$HEALTH_DIR/last_success.json" ]; then
    LAST_RUN=$(cat "$HEALTH_DIR/last_success.json" | grep -o '"last_run": "[^"]*"' | cut -d'"' -f4)
    STATUS=$(cat "$HEALTH_DIR/last_success.json" | grep -o '"status": "[^"]*"' | cut -d'"' -f4)
    
    if [ "$LAST_RUN" == "$DATE" ] && [ "$STATUS" == "success" ]; then
        echo -e "${GREEN}✓${NC} 今日运行状态: SUCCESS"
    else
        echo -e "${YELLOW}⚠${NC} 今日运行状态: $STATUS (上次成功: $LAST_RUN)"
    fi
    echo "   健康文件: $HEALTH_DIR/last_success.json"
    CHECKS_PASSED=$((CHECKS_PASSED + 1))
else
    echo -e "${RED}✗${NC} 未找到健康状态文件"
fi

echo ""

# ═══════════════════════════════════════════════════════════
# 5. 检查 Telegram 发送记录
# ═══════════════════════════════════════════════════════════
echo -e "${CYAN}📱 Telegram 发送检查${NC}"
echo "──────────────────────────────────────────────────────────"

SENT_DIR="$DATA_DIR/triage/sent"
if [ -d "$SENT_DIR" ]; then
    TODAY_SENT=$(find "$SENT_DIR" -name "sent_${DATE_STRIPPED}_*" -type f 2>/dev/null | wc -l)
    if [ "$TODAY_SENT" -gt 0 ]; then
        echo -e "${GREEN}✓${NC} 今日已发送 $TODAY_SENT 条 Telegram 消息"
        CHECKS_PASSED=$((CHECKS_PASSED + 1))
    else
        echo -e "${RED}✗${NC} 今日未发送 Telegram 消息"
    fi
else
    echo -e "${RED}✗${NC} 未找到发送记录目录"
fi

echo ""

# ═══════════════════════════════════════════════════════════
# 6. 调用系统健康检查（如果存在）
# ═══════════════════════════════════════════════════════════
if [ -f "$WORKSPACE/scripts/system_health_check.py" ]; then
    echo -e "${CYAN}🔧 系统健康检查${NC}"
    echo "──────────────────────────────────────────────────────────"
    python3 "$WORKSPACE/scripts/system_health_check.py" 2>/dev/null || echo -e "${YELLOW}⚠${NC} 系统健康检查运行失败"
    echo ""
fi

# ═══════════════════════════════════════════════════════════
# 7. 总体状态评估
# ═══════════════════════════════════════════════════════════
echo "══════════════════════════════════════════════════════════"
echo "  📊 总体状态评估"
echo "══════════════════════════════════════════════════════════"
echo ""

# 计算通过率
PASS_RATE=$((CHECKS_PASSED * 100 / CHECKS_TOTAL))

if [ "$CHECKS_PASSED" -eq "$CHECKS_TOTAL" ]; then
    echo -e "${GREEN}🟢 FULLY RUNNING${NC}"
    echo "   所有检查通过 ($CHECKS_PASSED/$CHECKS_TOTAL)"
elif [ "$CHECKS_PASSED" -ge $((CHECKS_TOTAL / 2)) ]; then
    echo -e "${YELLOW}🟡 PARTIAL RUN${NC}"
    echo "   部分完成 ($CHECKS_PASSED/$CHECKS_TOTAL, ${PASS_RATE}%)"
else
    echo -e "${RED}🔴 NOT RUNNING${NC}"
    echo "   大部分未完成 ($CHECKS_PASSED/$CHECKS_TOTAL, ${PASS_RATE}%)"
fi

echo ""
echo -e "${CYAN}📁 关键文件路径${NC}"
echo "──────────────────────────────────────────────────────────"
echo "  今日日志:     $LOGS_DIR/start_daily_${DATE}.log"
echo "  今日数据:     $DATA_DIR/incoming/"
echo "  Triage 文件:  $LATEST_TRIAGE"
echo "  Cases 文件:   $LATEST_CASES"
echo "  健康状态:     $HEALTH_DIR/last_success.json"
echo ""

# 给出操作建议
echo "══════════════════════════════════════════════════════════"
echo "  💡 操作建议"
echo "══════════════════════════════════════════════════════════"
echo ""

if [ "$CHECKS_PASSED" -eq "$CHECKS_TOTAL" ]; then
    echo -e "${GREEN}✓${NC} 今日流程已完成，无需操作"
    echo ""
    echo "  明天继续: make start"
elif [ -f "$DATA_DIR/incoming/daily_targets_${DATE_STRIPPED}.json" ]; then
    echo -e "${YELLOW}⚠${NC} 目标已选择但未完成扫描"
    echo ""
    echo "  建议操作: make restart"
    echo "  或手动运行: python3 scripts/run_daily_pipeline.py --notify"
else
    echo -e "${RED}✗${NC} 今日流程尚未开始或中途失败"
    echo ""
    echo "  建议操作: make start"
    echo "  或查看日志: tail -f $LOGS_DIR/start_daily_${DATE}.log"
fi

echo ""
echo "══════════════════════════════════════════════════════════"
