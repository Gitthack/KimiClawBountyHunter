import os
import sys
from typing import Any

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from config.settings import get_settings
from adapters.task_executor import TaskExecutor, OutputFormatter
from tg_app.router import CommandRouter
from agents.research_agent import ResearchAgent
from signals.wallet_analyzer import WalletAnalyzer
from scheduler.alpha_feed import AlphaFeed

settings = get_settings()
executor = TaskExecutor()
formatter = OutputFormatter()
router = CommandRouter()
research_agent = ResearchAgent()
wallet_analyzer = WalletAnalyzer()
alpha_feed = AlphaFeed()

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "🚀 Crystal Research Bot v3\n\n"
        "可用命令:\n"
        "/research <主题> - 项目研究\n"
        "/xscan <账号> - X监控\n"
        "/airdrop [链] [阶段] - 空投筛选\n"
        "/defi <协议> - DeFi数据\n"
        "/trend - 热点叙事\n"
        "/alpha - 每日Alpha\n"
        "/wallet <地址> - 钱包分析\n"
        "/history [类别] - 查看最近记录\n\n"
        "示例: /research EigenLayer"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "📖 使用帮助\n\n"
        "/research <主题> [deep|normal]\n"
        "/xscan <账号> [数量]\n"
        "/airdrop [eth|arb|all] [confirmed|rumor]\n"
        "/defi <协议>\n"
        "/trend - 扫描热点方向\n"
        "/alpha - 生成 Alpha 报告\n"
        "/wallet <地址> - 分析钱包\n"
        "/history [类别] - 查看最近记录"
    )

async def trend_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    try:
        result = await research_agent.get_trending()
        lines = ["🔥 热点方向"]
        for item in result.get("narratives", []):
            lines.append(f" • {item}")
        lines.append("\n🎯 热门项目:")
        for project in result.get("projects", [])[:3]:
            lines.append(f" • {project.get('name', 'Unknown')}")
        await update.message.reply_text("\n".join(lines))
    except Exception:
        await update.message.reply_text("❌ 获取趋势失败")

async def alpha_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    try:
        feed = await alpha_feed.generate_daily()
        text = alpha_feed.format_telegram(feed)
        await update.message.reply_text(text)
    except Exception:
        await update.message.reply_text("❌ 生成 Alpha 失败")

async def wallet_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    args = context.args
    if not args:
        await update.message.reply_text("⚠️ 请提供钱包地址，例如: /wallet 0x1234...")
        return
    address = args[0]
    try:
        result = await wallet_analyzer.analyze(address)
        if not result.get("ok"):
            await update.message.reply_text("❌ 地址分析失败")
            return
        lines = [
            "👤 钱包画像",
            f"地址: {result.get('address')}",
            f"类型: {result.get('category')}",
            f"活跃度: {result.get('activity')}",
            "\n常用协议:",
        ]
        for protocol in result.get("protocols", []):
            lines.append(f" • {protocol}")
        await update.message.reply_text("\n".join(lines))
    except Exception:
        await update.message.reply_text("❌ 分析失败")

async def history_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    records = executor.memory.get_all()
    lines = ["📋 最近记录"]
    for category, items in records.items():
        if items:
            lines.append(f"\n{category}:")
            for item in items[:5]:
                lines.append(f" • {item}")
    if len(lines) == 1:
        lines.append("\n暂无记录")
    await update.message.reply_text("\n".join(lines))

async def research_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = update.message.text or ""
    parsed = router.parse(text)
    if parsed.get("error"):
        await update.message.reply_text(f"⚠️ {parsed['error']}")
        return
    task = {
        "skill": parsed["skill"],
        "params": parsed["params"],
    }
    result = await executor.execute(task)
    await update.message.reply_text(formatter.format(result))

async def xscan_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = update.message.text or ""
    parsed = router.parse(text)
    if parsed.get("error"):
        await update.message.reply_text(f"⚠️ {parsed['error']}")
        return
    task = {
        "skill": parsed["skill"],
        "params": parsed["params"],
    }
    result = await executor.execute(task)
    await update.message.reply_text(formatter.format(result))

async def airdrop_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = update.message.text or ""
    parsed = router.parse(text)
    if parsed.get("error"):
        await update.message.reply_text(f"⚠️ {parsed['error']}")
        return
    task = {
        "skill": parsed["skill"],
        "params": parsed["params"],
    }
    result = await executor.execute(task)
    await update.message.reply_text(formatter.format(result))

async def defi_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = update.message.text or ""
    parsed = router.parse(text)
    if parsed.get("error"):
        await update.message.reply_text(f"⚠️ {parsed['error']}")
        return
    task = {
        "skill": parsed["skill"],
        "params": parsed["params"],
    }
    result = await executor.execute(task)
    await update.message.reply_text(formatter.format(result))

async def error_handler(update: Any, context: ContextTypes.DEFAULT_TYPE) -> None:
    print(f"Error: {context.error}")
    if update and getattr(update, "effective_message", None):
        await update.effective_message.reply_text("❌ 处理出错，请重试")

def main() -> None:
    if not settings.TELEGRAM_BOT_TOKEN:
        print("错误: TELEGRAM_BOT_TOKEN 未设置")
        sys.exit(1)
    application = Application.builder().token(settings.TELEGRAM_BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("research", research_command))
    application.add_handler(CommandHandler("xscan", xscan_command))
    application.add_handler(CommandHandler("airdrop", airdrop_command))
    application.add_handler(CommandHandler("defi", defi_command))
    application.add_handler(CommandHandler("trend", trend_command))
    application.add_handler(CommandHandler("alpha", alpha_command))
    application.add_handler(CommandHandler("wallet", wallet_command))
    application.add_handler(CommandHandler("history", history_command))
    application.add_error_handler(error_handler)
    print("🚀 Crystal v3 启动中...")
    application.run_polling()

if __name__ == "__main__":
    main()
