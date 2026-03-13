# Makefile - Phase 17.2: Three-Command Ops Mode
# Kimi Claw Bounty Hunter - 简化操作入口

.PHONY: start status restart help

# 默认命令
.DEFAULT_GOAL := help

# ═══════════════════════════════════════════════════════════
# 三命令操作模式
# ═══════════════════════════════════════════════════════════

## start: 一键启动今日完整 Bounty Radar 流程
start:
	@echo "🚀 启动今日 Bounty Radar..."
	@./scripts/start_daily.sh

## status: 一键查看今日系统状态
status:
	@./scripts/status_daily.sh

## restart: 今天流程失败后，一键重启
restart:
	@echo "🔄 重启今日 Bounty Radar..."
	@./scripts/restart_daily.sh

# ═══════════════════════════════════════════════════════════
# 辅助命令
# ═══════════════════════════════════════════════════════════

## help: 显示帮助信息
help:
	@echo ""
	@echo "╔════════════════════════════════════════════════════════╗"
	@echo "║     🎯 Kimi Claw Bounty Hunter - 三命令操作模式        ║"
	@echo "╚════════════════════════════════════════════════════════╝"
	@echo ""
	@echo "  命令:                作用:"
	@echo "  ──────────────────────────────────────────────────────"
	@echo "  make start      一键启动今日完整流程"
	@echo "  make status     一键查看今日系统状态"
	@echo "  make restart    今天流程失败后，一键重启"
	@echo "  make help       显示此帮助信息"
	@echo ""
	@echo "  📋 推荐每日操作顺序:"
	@echo "  ──────────────────────────────────────────────────────"
	@echo "  1. make start   - 早上启动今日流程"
	@echo "  2. make status  - 随时检查运行状态"
	@echo "  3. make restart - 如果失败，一键恢复"
	@echo ""
	@echo "  📁 重要路径:"
	@echo "  ──────────────────────────────────────────────────────"
	@echo "  日志:    logs/start_daily_YYYYMMDD.log"
	@echo "  数据:    data/incoming/"
	@echo "  健康:    data/health/last_success.json"
	@echo ""
