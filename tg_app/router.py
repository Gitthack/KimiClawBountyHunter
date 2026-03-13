#!/usr/bin/env python3
from typing import Any


class CommandRouter:
    def parse(self, text: str) -> dict[str, Any]:
        if not text.startswith("/"):
            return {"skill": "", "params": {}, "error": "无效命令"}
        
        parts = text[1:].split(maxsplit=1)
        if not parts:
            return {"skill": "", "params": {}, "error": "空命令"}
        
        cmd = parts[0].lower()
        rest = parts[1] if len(parts) > 1 else ""
        
        if cmd in ("research", "r"):
            return self._parse_research(rest)
        elif cmd in ("xscan", "x", "scout"):
            return self._parse_xscan(rest)
        elif cmd in ("airdrop", "ad"):
            return self._parse_airdrop(rest)
        elif cmd in ("defi", "d"):
            return self._parse_defi(rest)
        else:
            return {"skill": "", "params": {}, "error": f"未知命令: /{cmd}"}
    
    def _parse_research(self, rest: str) -> dict[str, Any]:
        depth = "brief"
        topic = rest.strip()
        
        if topic.startswith("deep "):
            depth = "deep"
            topic = topic[5:]
        elif topic.startswith("normal "):
            depth = "normal"
            topic = topic[7:]
        
        return {
            "skill": "research",
            "params": {
                "topic": topic or "Unknown",
                "depth": depth,
            }
        }
    
    def _parse_xscan(self, rest: str) -> dict[str, Any]:
        parts = rest.split()
        handle = parts[0] if parts else "unknown"
        count = 5
        
        if len(parts) > 1 and parts[1].isdigit():
            count = int(parts[1])
        
        return {
            "skill": "x-scout",
            "params": {
                "handle": handle.lstrip("@"),
                "count": count,
            }
        }
    
    def _parse_airdrop(self, rest: str) -> dict[str, Any]:
        parts = rest.split()
        chain = "all"
        stage = "confirmed"
        
        for p in parts:
            if p.lower() in ("eth", "arb", "base", "zksync", "linea"):
                chain = p.lower()
            elif p.lower() in ("confirmed", "rumor"):
                stage = p.lower()
        
        return {
            "skill": "airdrop-hunter",
            "params": {
                "chain": chain,
                "stage": stage,
            }
        }
    
    def _parse_defi(self, rest: str) -> dict[str, Any]:
        query = rest.strip()
        metric = "all"
        
        for m in ("tvl", "apy", "fee", "volume"):
            if query.endswith(f" 的 {m}") or query.endswith(f" {m}"):
                query = query[:-(len(m) + 2)].strip()
                metric = m
                break
        
        return {
            "skill": "defi-data",
            "params": {
                "query": query or "unknown",
                "metric": metric,
            }
        }


if __name__ == "__main__":
    router = CommandRouter()
    
    tests = [
        "/research EigenLayer",
        "/xscan vitalik 10",
        "/airdrop arb confirmed",
        "/defi Lido 的 tvl",
    ]
    
    for t in tests:
        print(f"{t} -> {router.parse(t)}")
