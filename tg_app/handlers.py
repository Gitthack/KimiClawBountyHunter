#!/usr/bin/env python3
import os
import sys
from typing import Any

from telegram import Update
from telegram.ext import ContextTypes

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from adapters.task_executor import TaskExecutor, OutputFormatter


executor = TaskExecutor()
formatter = OutputFormatter()


async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "🚀 Crystal Research Bot\n\n"
        "可用命令:\n"
        "/research <主题> - 项目研究\n"
        "/xscan <账号> - X监控\n"
        "/airdrop [链] [阶段] - 空投筛选\n"
        "/defi <协议> - DeFi数据\n"
        "/help - 查看帮助"
    )


async def help_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "📖 使用帮助\n\n"
        "/research <主题> [deep|normal]\n"
        "  例: /research EigenLayer\n\n"
        "/xscan <账号> [数量]\n"
        "  例: /xscan vitalik\n\n"
        "/airdrop [eth|arb|base|all] [confirmed|rumor]\n"
        "  例: /airdrop arb confirmed\n\n"
        "/defi <协议>\n"
        "  例: /defi Lido"
    )


async def research_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    args = context.args
    if not args:
        await update.message.reply_text("⚠️ 请提供研究主题，例如: /research EigenLayer")
        return
    
    depth = "brief"
    topic_parts = []
    
    for i, arg in enumerate(args):
        if arg == "deep" and i == 0:
            depth = "deep"
        elif arg == "normal" and i == 0:
            depth = "normal"
        else:
            topic_parts.append(arg)
    
    topic = " ".join(topic_parts) if topic_parts else " ".join(args)
    
    task = {
        "skill": "research",
        "params": {"topic": topic, "depth": depth}
    }
    
    result = await executor.execute(task)
    await update.message.reply_text(formatter.format(result))


async def xscan_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    args = context.args
    if not args:
        await update.message.reply_text("⚠️ 请提供 X 账号，例如: /xscan vitalik")
        return
    
    handle = args[0].lstrip("@")
    count = 5
    
    if len(args) > 1 and args[1].isdigit():
        count = int(args[1])
    
    task = {
        "skill": "x-scout",
        "params": {"handle": handle, "count": count}
    }
    
    result = await executor.execute(task)
    await update.message.reply_text(formatter.format(result))


async def airdrop_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    args = context.args
    
    chain = "all"
    stage = "confirmed"
    
    for arg in args:
        if arg.lower() in ("eth", "arb", "base", "zksync", "linea"):
            chain = arg.lower()
        elif arg.lower() in ("confirmed", "rumor"):
            stage = arg.lower()
    
    task = {
        "skill": "airdrop-hunter",
        "params": {"chain": chain, "stage": stage}
    }
    
    result = await executor.execute(task)
    await update.message.reply_text(formatter.format(result))


async def defi_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    args = context.args
    if not args:
        await update.message.reply_text("⚠️ 请提供协议名称，例如: /defi Lido")
        return
    
    query = " ".join(args)
    metric = "all"
    
    for m in ("tvl", "apy", "fee", "volume"):
        if query.endswith(f" 的{m}") or query.endswith(f" {m}"):
            query = query[:-(len(m) + 2)].strip()
            metric = m
            break
    
    task = {
        "skill": "defi-data",
        "params": {"query": query, "metric": metric}
    }
    
    result = await executor.execute(task)
    await update.message.reply_text(formatter.format(result))


if __name__ == "__main__":
    import asyncio
    
    async def test():
        class FakeUpdate:
            class FakeMessage:
                async def reply_text(self, text):
                    print(text)
            message = FakeMessage()
        
        class FakeContext:
            args = ["EigenLayer"]
        
        await research_handler(FakeUpdate(), FakeContext())
    
    asyncio.run(test())
