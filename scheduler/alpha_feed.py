import asyncio
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.research_agent import ResearchAgent
from utils.logger import get_logger

logger = get_logger("alpha_feed")


class AlphaFeed:
    def __init__(self):
        self.agent = ResearchAgent()
    
    async def generate_daily(self) -> dict:
        logger.info("Generating daily alpha feed...")
        
        alpha = await self.agent.generate_alpha()
        
        feed = {
            "date": datetime.now().strftime("%Y-%m-%d"),
            "title": "📊 Daily Alpha Feed",
            "narratives": alpha.get("narratives", []),
            "projects": alpha.get("top_projects", []),
            "airdrops": alpha.get("airdrop_opportunities", []),
        }
        
        return feed
    
    def format_telegram(self, feed: dict) -> str:
        lines = [
            f"📊 Daily Alpha | {feed['date']}",
            "",
            "🔥 热点叙事:"
        ]
        
        for n in feed.get("narratives", []):
            lines.append(f"  • {n}")
        
        lines.extend(["", "🎯 关注项目:"])
        for p in feed.get("projects", [])[:3]:
            lines.append(f"  • {p.get('name', 'Unknown')}")
        
        lines.extend(["", "🪂 空投机会:"])
        for a in feed.get("airdrops", [])[:2]:
            lines.append(f"  • {a.get('name', 'Unknown')}")
        
        return "\n".join(lines)
