import os
from typing import Any

import requests


class FirecrawlClient:
    BASE_URL = "https://api.firecrawl.dev/v1"

    def __init__(self, api_key: str | None = None, timeout: int | None = None) -> None:
        self.api_key = api_key or os.getenv("FIRECRAWL_API_KEY")
        self.timeout = timeout or int(os.getenv("REQUEST_TIMEOUT", "30"))

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def search(self, query: str, limit: int = 5) -> dict[str, Any]:
        if not self.api_key:
            return {
                "ok": False,
                "source": "firecrawl",
                "data": None,
                "error": "FIRECRAWL_API_KEY 未配置",
            }

        payload = {
            "query": query,
            "limit": limit,
        }

        try:
            response = requests.post(
                f"{self.BASE_URL}/search",
                headers=self._headers(),
                json=payload,
                timeout=self.timeout,
            )
            response.raise_for_status()
            body = response.json()
            items = body.get("data", []) or []

            return {
                "ok": True,
                "source": "firecrawl",
                "data": {
                    "query": query,
                    "results": items,
                    "total": len(items),
                },
                "error": None,
            }
        except requests.exceptions.Timeout:
            return {
                "ok": False,
                "source": "firecrawl",
                "data": None,
                "error": f"搜索超时（{self.timeout}s）",
            }
        except requests.exceptions.RequestException as exc:
            return {
                "ok": False,
                "source": "firecrawl",
                "data": None,
                "error": f"请求失败: {exc}",
            }

    def scrape(self, url: str) -> dict[str, Any]:
        if not self.api_key:
            return {
                "ok": False,
                "source": "firecrawl",
                "data": None,
                "error": "FIRECRAWL_API_KEY 未配置",
            }

        payload = {
            "url": url,
            "formats": ["markdown"],
        }

        try:
            response = requests.post(
                f"{self.BASE_URL}/scrape",
                headers=self._headers(),
                json=payload,
                timeout=self.timeout,
            )
            response.raise_for_status()
            body = response.json()
            data = body.get("data", {}) or {}
            metadata = data.get("metadata", {}) or {}

            return {
                "ok": True,
                "source": "firecrawl",
                "data": {
                    "url": url,
                    "title": metadata.get("title", ""),
                    "content": data.get("markdown", ""),
                    "metadata": metadata,
                },
                "error": None,
            }
        except requests.exceptions.Timeout:
            return {
                "ok": False,
                "source": "firecrawl",
                "data": None,
                "error": f"抓取超时（{self.timeout}s）",
            }
        except requests.exceptions.RequestException as exc:
            return {
                "ok": False,
                "source": "firecrawl",
                "data": None,
                "error": f"请求失败: {exc}",
            }


if __name__ == "__main__":
    client = FirecrawlClient()
    print(client.search("EigenLayer", limit=2))
