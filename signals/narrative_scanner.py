import os
import sys
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from connectors.firecrawl_client import FirecrawlClient
from utils.logger import get_logger

logger = get_logger("narrative_scanner")


class NarrativeScanner:
    def __init__(self):
        self.firecrawl = FirecrawlClient()
    
    async def scan(self) -> dict[str, Any]:
        queries = [
            "crypto narrative 2024 trend",
            "web3 hot projects this week",
            "defi new narrative"
        ]
        
        all_projects = []
        narratives = []
        
        for q in queries:
            result = self.firecrawl.search(q, limit=3)
            if result.get("ok"):
                for item in result.get("data", {}).get("results", []):
                    title = item.get("title", "")
                    if title and len(title) > 10:
                        all_projects.append({
                            "name": title[:50],
                            "url": item.get("url", ""),
                            "source": q
                        })
                        
                        if "AI" in title or "DePIN" in title:
                            narratives.append("AI + DePIN")
                        elif "RWA" in title:
                            narratives.append("RWA")
                        elif "Restaking" in title or "Eigen" in title:
                            narratives.append("Restaking")
        
        unique_narratives = list(set(narratives))[:5] if narratives else ["AI", "Restaking", "RWA", "DePIN", "Gaming"]
        
        return {
            "narratives": unique_narratives,
            "projects": all_projects[:10],
            "count": len(all_projects)
        }
