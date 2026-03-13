import os
from typing import Any

import requests


class DefiLlamaClient:
    BASE_URL = "https://api.llama.fi"

    def __init__(self, timeout: int | None = None) -> None:
        self.timeout = timeout or int(os.getenv("REQUEST_TIMEOUT", "30"))

    def _get(self, endpoint: str) -> Any:
        response = requests.get(
            f"{self.BASE_URL}{endpoint}",
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def get_protocol(self, protocol_name: str) -> dict[str, Any]:
        try:
            protocols = self._get("/protocols")

            slug = None
            for item in protocols:
                name = str(item.get("name", "")).lower()
                item_slug = str(item.get("slug", "")).lower()
                target = protocol_name.lower()
                if name == target or item_slug == target:
                    slug = item.get("slug")
                    break

            if not slug:
                slug = protocol_name.lower().replace(" ", "-")

            data = self._get(f"/protocol/{slug}")

            tvl_series = data.get("tvl", []) or []
            current_tvl = 0.0
            change_24h = 0.0

            if tvl_series:
                last_item = tvl_series[-1]
                current_tvl = float(last_item.get("totalLiquidityUSD", 0) or 0)
                if len(tvl_series) >= 2:
                    prev_item = tvl_series[-2]
                    prev_tvl = float(prev_item.get("totalLiquidityUSD", 0) or 0)
                    if prev_tvl > 0:
                        change_24h = ((current_tvl - prev_tvl) / prev_tvl) * 100

            return {
                "ok": True,
                "source": "defillama",
                "data": {
                    "name": data.get("name") or protocol_name,
                    "slug": slug,
                    "chain": data.get("chain", "[未找到]"),
                    "category": data.get("category", "[未找到]"),
                    "tvl": current_tvl,
                    "tvl_change_24h": change_24h,
                    "chains": data.get("chains", []) or [],
                    "url": data.get("url", ""),
                    "description": data.get("description", ""),
                },
                "error": None,
            }
        except requests.exceptions.Timeout:
            return {
                "ok": False,
                "source": "defillama",
                "data": None,
                "error": f"请求超时（{self.timeout}s）",
            }
        except requests.exceptions.HTTPError as exc:
            status_code = exc.response.status_code if exc.response is not None else "unknown"
            if status_code == 404:
                message = f"未找到协议: {protocol_name}"
            else:
                message = f"HTTP 错误: {status_code}"
            return {
                "ok": False,
                "source": "defillama",
                "data": None,
                "error": message,
            }
        except requests.exceptions.RequestException as exc:
            return {
                "ok": False,
                "source": "defillama",
                "data": None,
                "error": f"请求失败: {exc}",
            }


if __name__ == "__main__":
    client = DefiLlamaClient()
    print(client.get_protocol("lido"))
