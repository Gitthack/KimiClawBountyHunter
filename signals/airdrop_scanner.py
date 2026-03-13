import os
import sys
from typing import Any

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from connectors.firecrawl_client import FirecrawlClient
from utils.logger import get_logger

logger = get_logger("airdrop_scanner")


class AirdropScanner:
    def __init__(self):
        self.firecrawl = FirecrawlClient()
    
    async def scan(self) -> dict[str, Any]:
        confirmed = []
        rumor = []
        early = []
        
        queries = [
            ("airdrop confirmed 2024", "confirmed"),
            ("airdrop rumor potential", "rumor"),
            ("testnet airdrop early", "early")
        ]
        
        for query, category in queries:
            result = self.firecrawl.search(query, limit=5)
            if result.get("ok"):
                for item in result.get("data", {}).get("results", []):
                    title = item.get("title", "")
                    if not title:
                        continue
                    
                    project = {
                        "name": title[:40],
                        "url": item.get("url", "")[:60],
                        "stage": category
                    }
                    
                    if category == "confirmed":
                        confirmed.append(project)
                    elif category == "rumor":
                        rumor.append(project)
                    else:
                        early.append(project)
        
        return {
            "confirmed": confirmed[:5],
            "rumor": rumor[:5],
            "early": early[:5],
            "total": len(confirmed) + len(rumor) + len(early)
        }
