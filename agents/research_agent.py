import asyncio
import os
import sys
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from adapters.task_executor import TaskExecutor, OutputFormatter
from signals.narrative_scanner import NarrativeScanner
from signals.airdrop_scanner import AirdropScanner
from utils.logger import get_logger

logger = get_logger("research_agent")


class ResearchAgent:
    def __init__(self):
        self.executor = TaskExecutor()
        self.formatter = OutputFormatter()
        self.narrative_scanner = NarrativeScanner()
        self.airdrop_scanner = AirdropScanner()
    
    async def generate_alpha(self, query: str = "") -> dict[str, Any]:
        narratives = await self.narrative_scanner.scan()
        airdrops = await self.airdrop_scanner.scan()
        
        return {
            "narratives": narratives.get("narratives", []),
            "top_projects": narratives.get("projects", [])[:5],
            "airdrop_opportunities": airdrops.get("confirmed", [])[:3],
            "timestamp": None,
            "query": query
        }
    
    async def research_topic(self, topic: str) -> dict[str, Any]:
        task = {
            "skill": "research",
            "params": {"topic": topic, "depth": "normal"}
        }
        result = await self.executor.execute(task)
        return {
            "topic": topic,
            "result": result,
            "formatted": self.formatter.format(result)
        }
    
    async def get_trending(self) -> dict[str, Any]:
        return await self.narrative_scanner.scan()
    
    async def get_airdrop_radar(self) -> dict[str, Any]:
        return await self.airdrop_scanner.scan()
