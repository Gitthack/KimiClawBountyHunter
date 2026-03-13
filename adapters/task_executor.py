import asyncio
import os
import sys
from typing import Any
from dataclasses import dataclass

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from connectors.firecrawl_client import FirecrawlClient
from connectors.defillama_client import DefiLlamaClient
from connectors.coingecko_client import CoinGeckoClient
from connectors.browser_adapter import BrowserAdapter
from utils.cache import SimpleTTLCache
from utils.memory import SimpleMemoryStore


@dataclass
class TaskResult:
    skill: str
    ok: bool
    source: str
    data: dict[str, Any]
    error: str | None = None
    cached: bool = False


class TaskExecutor:
    def __init__(self):
        self.firecrawl = FirecrawlClient()
        self.defillama = DefiLlamaClient()
        self.coingecko = CoinGeckoClient()
        self.browser = BrowserAdapter()
        self.cache = SimpleTTLCache()
        self.memory = SimpleMemoryStore()

    async def execute(self, task: dict[str, Any]) -> TaskResult:
        skill = task.get("skill", "")
        params = task.get("params", {})

        handlers: dict[str, Any] = {
            "research": self._execute_research,
            "x-scout": self._execute_xscout,
            "airdrop-hunter": self._execute_airdrop,
            "defi-data": self._execute_defi,
        }

        handler = handlers.get(skill)
        if not handler:
            return TaskResult(
                skill=skill,
                ok=False,
                source="none",
                data={},
                error=f"未知 skill: {skill}"
            )

        try:
            return await handler(params)
        except Exception as e:
            return TaskResult(
                skill=skill,
                ok=False,
                source="error",
                data={},
                error=str(e)
            )

    async def _execute_research(self, params: dict[str, Any]) -> TaskResult:
        topic = params.get("topic", "Unknown")
        depth = params.get("depth", "brief")

        cache_key = f"research:{topic}:{depth}"
        cached = self.cache.get(cache_key)
        if cached:
            result_data = cached.get("data", {})
            return TaskResult(
                skill="research",
                ok=True,
                source=cached.get("source", "cache"),
                data=result_data,
                cached=True
            )

        findings: list[str] = []
        sources: list[str] = []

        search_result = self.firecrawl.search(f"{topic} protocol", limit=3)
        if search_result.get("ok"):
            sources.append("firecrawl")
            for r in search_result.get("data", {}).get("results", [])[:3]:
                title = r.get("title", "")
                if title:
                    findings.append(title[:100])
        else:
            findings.append(f"[未找到] {search_result.get('error', '')}")

        coin_result = self.coingecko.search_coin(topic)
        if coin_result.get("ok"):
            sources.append("coingecko")
            coin_id = coin_result.get("data", {}).get("best_match", {}).get("id")
            if coin_id:
                market = self.coingecko.get_coin_market_data(coin_id)
                if market.get("ok"):
                    price = market.get("data", {}).get("current_price")
                    change = market.get("data", {}).get("price_change_24h")
                    if price:
                        findings.append(f"价格: ${price} (24h {change:+.2f}%)" if change else f"价格: ${price}")

        has_real_data = any(not f.startswith("[") for f in findings)

        result_data = {
            "topic": topic,
            "depth": depth,
            "conclusion": f"{topic} 信息整理完成" if has_real_data else f"{topic} [数据暂不可用]",
            "findings": findings if findings else ["[数据暂不可用]"],
            "risks": ["[未明确]"],
            "watchlist": ["官方文档更新"],
        }

        self.cache.set(cache_key, {"data": result_data, "source": ",".join(sources)}, ttl_seconds=600)
        self.memory.add_record("research", topic)

        return TaskResult(
            skill="research",
            ok=len(sources) > 0,
            source=",".join(sources) if sources else "none",
            data=result_data
        )

    async def _execute_xscout(self, params: dict[str, Any]) -> TaskResult:
        handle = params.get("handle", "unknown")
        count = params.get("count", 5)

        cache_key = f"xscout:{handle}:{count}"
        cached = self.cache.get(cache_key)
        if cached:
            return TaskResult(
                skill="x-scout",
                ok=True,
                source=cached.get("source", "cache"),
                data=cached.get("data", {}),
                cached=True
            )

        tweets: list[dict[str, str]] = []
        sources: list[str] = []

        result = self.firecrawl.search(f"@{handle} twitter", limit=count)
        if result.get("ok"):
            sources.append("firecrawl")
            for i, item in enumerate(result.get("data", {}).get("results", [])[:count]):
                tweets.append({
                    "time": str(i + 1),
                    "summary": (item.get("title") or "[未找到]")[:80],
                    "views": "[未明确]",
                    "retweets": "[未明确]",
                    "likes": "[未明确]",
                })
        else:
            tweets.append({
                "time": "[未找到]",
                "summary": f"[数据暂不可用] {result.get('error', '')}",
                "views": "-",
                "retweets": "-",
                "likes": "-",
            })

        result_data = {
            "handle": handle,
            "tweets": tweets,
            "tags": ["[未找到]"],
            "sentiment": "[未明确]",
        }

        self.cache.set(cache_key, {"data": result_data, "source": ",".join(sources)}, ttl_seconds=300)
        self.memory.add_record("x-scout", handle)

        return TaskResult(
            skill="x-scout",
            ok=len(sources) > 0,
            source=",".join(sources) if sources else "none",
            data=result_data
        )

    async def _execute_airdrop(self, params: dict[str, Any]) -> TaskResult:
        chain = params.get("chain", "all")
        stage = params.get("stage", "confirmed")

        cache_key = f"airdrop:{chain}:{stage}"
        cached = self.cache.get(cache_key)
        if cached:
            return TaskResult(
                skill="airdrop-hunter",
                ok=True,
                source=cached.get("source", "cache"),
                data=cached.get("data", {}),
                cached=True
            )

        opportunities: list[dict[str, str]] = []
        sources: list[str] = []

        query = f"airdrop {chain} 2024" if chain != "all" else "crypto airdrop 2024"
        result = self.firecrawl.search(query, limit=5)

        if result.get("ok"):
            sources.append("firecrawl")
            for r in result.get("data", {}).get("results", [])[:3]:
                opportunities.append({
                    "name": r.get("title", "[未找到]")[:30],
                    "chain": chain if chain != "all" else "[未明确]",
                    "stage": stage,
                    "action": f"查看: {r.get('url', '')[:40]}...",
                    "deadline": "[未明确]",
                    "risks": "[未明确]",
                    "cost": "[未明确]",
                })
        else:
            opportunities.append({
                "name": "[数据暂不可用]",
                "chain": chain,
                "stage": stage,
                "action": f"[未找到] {result.get('error', '')}",
                "deadline": "[未明确]",
                "risks": "[未明确]",
                "cost": "[未明确]",
            })

        result_data = {
            "filter": {"chain": chain, "stage": stage},
            "count": len(opportunities),
            "opportunities": opportunities,
        }

        self.cache.set(cache_key, {"data": result_data, "source": ",".join(sources)}, ttl_seconds=300)
        self.memory.add_record("airdrop", f"{chain}:{stage}")

        return TaskResult(
            skill="airdrop-hunter",
            ok=len(sources) > 0,
            source=",".join(sources) if sources else "none",
            data=result_data
        )

    async def _execute_defi(self, params: dict[str, Any]) -> TaskResult:
        query = params.get("query", "unknown")

        cache_key = f"defi:{query}"
        cached = self.cache.get(cache_key)
        if cached:
            return TaskResult(
                skill="defi-data",
                ok=True,
                source=cached.get("source", "cache"),
                data=cached.get("data", {}),
                cached=True
            )

        protocol_data: dict[str, str] = {
            "tvl": "[未找到]",
            "tvl_change": "[未找到]",
            "volume_24h": "[未找到]",
            "trend": "[未明确]",
        }
        sources: list[str] = []

        llama = self.defillama.get_protocol(query)
        if llama.get("ok"):
            sources.append("defillama")
            data = llama.get("data", {})
            tvl = data.get("tvl", 0)
            if tvl >= 1e9:
                protocol_data["tvl"] = f"${tvl/1e9:.2f}B"
            elif tvl > 0:
                protocol_data["tvl"] = f"${tvl/1e6:.1f}M"
            change = data.get("tvl_change_24h", 0)
            protocol_data["tvl_change"] = f"{change:+.2f}%"
            protocol_data["trend"] = "上升" if change > 0 else "下降" if change < 0 else "平稳"
        else:
            protocol_data["tvl"] = f"[未找到] {llama.get('error', '')}"

        coin_search = self.coingecko.search_coin(query)
        if coin_search.get("ok"):
            coin_id = coin_search.get("data", {}).get("best_match", {}).get("id")
            if coin_id:
                market_data = self.coingecko.get_coin_market_data(coin_id)
                if market_data.get("ok"):
                    sources.append("coingecko")
                    vol = market_data.get("data", {}).get("total_volume", 0)
                    if vol:
                        protocol_data["volume_24h"] = f"${vol/1e6:.1f}M"

        result_data = {
            "protocol": query,
            "data": protocol_data,
        }

        self.cache.set(cache_key, {"data": result_data, "source": ",".join(sources)}, ttl_seconds=180)
        self.memory.add_record("defi", query)

        return TaskResult(
            skill="defi-data",
            ok=len(sources) > 0,
            source=",".join(sources) if sources else "none",
            data=result_data
        )


class OutputFormatter:
    @staticmethod
    def format(result: TaskResult) -> str:
        if not result.ok:
            return f"❌ 执行出错: {result.error}"

        cached_mark = " [缓存]" if getattr(result, 'cached', False) else ""

        formatters: dict[str, Any] = {
            "research": OutputFormatter._format_research,
            "x-scout": OutputFormatter._format_xscout,
            "airdrop-hunter": OutputFormatter._format_airdrop,
            "defi-data": OutputFormatter._format_defi,
        }

        fmt = formatters.get(result.skill)
        if fmt:
            text = fmt(result.data)
            return f"{text}{cached_mark}"

        return str(result.data)

    @staticmethod
    def _format_research(data: dict[str, Any]) -> str:
        findings = "\n".join([f"• {f}" for f in data.get("findings", [])])
        return (
            f"📌 {data.get('conclusion')}\n\n"
            f"🔍 核心发现\n{findings}\n\n"
            f"⚠️ 注意: {', '.join(data.get('risks', []))}\n"
            f"💡 可关注: {', '.join(data.get('watchlist', []))}"
        )

    @staticmethod
    def _format_xscout(data: dict[str, Any]) -> str:
        handle = data.get("handle")
        tweets = data.get("tweets", [])
        tweets_text = "\n\n".join([
            f"{i+1}. 【{t['time']}】{t['summary']}"
            for i, t in enumerate(tweets)
        ])
        return (
            f"👤 @{handle}\n\n"
            f"📝 关键推文\n{tweets_text}\n\n"
            f"🏷️ 标签: {', '.join(data.get('tags', []))}"
        )

    @staticmethod
    def _format_airdrop(data: dict[str, Any]) -> str:
        ops = data.get("opportunities", [])
        ops_text = "\n\n".join([
            f"─── {op['name']} ───\n"
            f"🔹 {op['chain']} | {op['stage']}\n"
            f"📝 {op['action']}\n"
            f"⏰ {op['deadline']}\n"
            f"⚠️ {op['risks']}\n"
            f"💰 {op['cost']}"
            for op in ops
        ])
        return (
            f"🎯 空投筛选 | 发现 {data.get('count', 0)} 个\n\n"
            f"{ops_text}\n\n"
            f"📌 提醒: 以上为公开信息，不构成建议。"
        )

    @staticmethod
    def _format_defi(data: dict[str, Any]) -> str:
        d = data.get("data", {})
        return (
            f"📊 {data.get('protocol')}\n\n"
            f"💰 TVL: {d.get('tvl')} ({d.get('tvl_change')})\n"
            f"📈 交易量: {d.get('volume_24h')}\n\n"
            f"📉 趋势: {d.get('trend')}"
        )


if __name__ == "__main__":
    async def main():
        executor = TaskExecutor()
        formatter = OutputFormatter()

        test_tasks = [
            {"skill": "research", "params": {"topic": "EigenLayer"}},
            {"skill": "x-scout", "params": {"handle": "vitalik"}},
            {"skill": "airdrop-hunter", "params": {"chain": "all"}},
            {"skill": "defi-data", "params": {"query": "lido"}},
        ]

        for task in test_tasks:
            print(f"\n=== {task['skill']} ===")
            result = await executor.execute(task)
            print(formatter.format(result))

        print("\n=== Cache Hit Test ===")
        result2 = await executor.execute({"skill": "research", "params": {"topic": "EigenLayer"}})
        print(formatter.format(result2))

    asyncio.run(main())
