import os
import time
from typing import Any

import requests


class CoinGeckoClient:
    PUBLIC_BASE_URL = "https://api.coingecko.com/api/v3"
    PRO_BASE_URL = "https://pro-api.coingecko.com/api/v3"

    def __init__(self, api_key: str | None = None, timeout: int | None = None) -> None:
        self.api_key = api_key or os.getenv("COINGECKO_API_KEY")
        self.timeout = timeout or int(os.getenv("REQUEST_TIMEOUT", "30"))
        self.base_url = self.PRO_BASE_URL if self.api_key else self.PUBLIC_BASE_URL
        self._last_request_ts = 0.0
        self._min_interval = 1.2 if not self.api_key else 0.2

    def _headers(self) -> dict[str, str]:
        headers: dict[str, str] = {}
        if self.api_key:
            headers["x-cg-pro-api-key"] = self.api_key
        return headers

    def _rate_limit(self) -> None:
        elapsed = time.time() - self._last_request_ts
        if elapsed < self._min_interval:
            time.sleep(self._min_interval - elapsed)
        self._last_request_ts = time.time()

    def _get(self, endpoint: str, params: dict[str, Any] | None = None) -> Any:
        self._rate_limit()
        response = requests.get(
            f"{self.base_url}{endpoint}",
            headers=self._headers(),
            params=params,
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def search_coin(self, query: str) -> dict[str, Any]:
        try:
            data = self._get("/search", params={"query": query})
            coins = data.get("coins", []) or []
            if not coins:
                return {
                    "ok": False,
                    "source": "coingecko",
                    "data": None,
                    "error": f"未找到代币: {query}",
                }
            return {
                "ok": True,
                "source": "coingecko",
                "data": {
                    "query": query,
                    "best_match": coins[0],
                    "matches": coins[:5],
                },
                "error": None,
            }
        except requests.exceptions.Timeout:
            return {
                "ok": False,
                "source": "coingecko",
                "data": None,
                "error": f"搜索超时（{self.timeout}s）",
            }
        except requests.exceptions.HTTPError as exc:
            status_code = exc.response.status_code if exc.response is not None else "unknown"
            if status_code == 429:
                message = "请求过于频繁"
            else:
                message = f"HTTP 错误: {status_code}"
            return {
                "ok": False,
                "source": "coingecko",
                "data": None,
                "error": message,
            }
        except requests.exceptions.RequestException as exc:
            return {
                "ok": False,
                "source": "coingecko",
                "data": None,
                "error": f"请求失败: {exc}",
            }

    def get_coin_market_data(self, coin_id: str) -> dict[str, Any]:
        params = {
            "localization": "false",
            "tickers": "false",
            "market_data": "true",
            "community_data": "false",
            "developer_data": "false",
            "sparkline": "false",
        }
        try:
            data = self._get(f"/coins/{coin_id}", params=params)
            market_data = data.get("market_data", {}) or {}
            return {
                "ok": True,
                "source": "coingecko",
                "data": {
                    "id": coin_id,
                    "name": data.get("name", ""),
                    "symbol": str(data.get("symbol", "")).upper(),
                    "current_price": market_data.get("current_price", {}).get("usd"),
                    "market_cap": market_data.get("market_cap", {}).get("usd"),
                    "total_volume": market_data.get("total_volume", {}).get("usd"),
                    "price_change_24h": market_data.get("price_change_percentage_24h"),
                },
                "error": None,
            }
        except requests.exceptions.Timeout:
            return {
                "ok": False,
                "source": "coingecko",
                "data": None,
                "error": f"获取数据超时（{self.timeout}s）",
            }
        except requests.exceptions.HTTPError as exc:
            status_code = exc.response.status_code if exc.response is not None else "unknown"
            if status_code == 404:
                message = f"未找到代币: {coin_id}"
            elif status_code == 429:
                message = "请求过于频繁"
            else:
                message = f"HTTP 错误: {status_code}"
            return {
                "ok": False,
                "source": "coingecko",
                "data": None,
                "error": message,
            }
        except requests.exceptions.RequestException as exc:
            return {
                "ok": False,
                "source": "coingecko",
                "data": None,
                "error": f"请求失败: {exc}",
            }


if __name__ == "__main__":
    client = CoinGeckoClient()
    print(client.search_coin("lido"))
