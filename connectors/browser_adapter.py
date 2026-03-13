import os
import re
from typing import Any

import requests


class BrowserAdapter:
    def __init__(self, timeout: int | None = None) -> None:
        self.timeout = timeout or int(os.getenv("REQUEST_TIMEOUT", "30"))
        self.user_agent = (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/123.0.0.0 Safari/537.36"
        )

    def fetch_page(self, url: str) -> dict[str, Any]:
        headers = {
            "User-Agent": self.user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "DNT": "1",
        }
        try:
            response = requests.get(
                url,
                headers=headers,
                timeout=self.timeout,
                allow_redirects=True,
            )
            response.raise_for_status()
            return {
                "ok": True,
                "source": "browser",
                "data": {
                    "url": url,
                    "status_code": response.status_code,
                    "title": self._extract_title(response.text),
                    "text_preview": response.text[:2000],
                },
                "error": None,
            }
        except requests.exceptions.Timeout:
            return {
                "ok": False,
                "source": "browser",
                "data": None,
                "error": f"页面加载超时（{self.timeout}s）",
            }
        except requests.exceptions.RequestException as exc:
            return {
                "ok": False,
                "source": "browser",
                "data": None,
                "error": f"页面抓取失败: {exc}",
            }

    def interact_required(self, url: str, reason: str) -> dict[str, Any]:
        return {
            "ok": False,
            "source": "browser",
            "data": {
                "url": url,
                "required_action": reason,
            },
            "error": f"页面需要交互: {reason}",
        }

    def check_x_profile(self, handle: str) -> dict[str, Any]:
        url = f"https://x.com/{handle}"
        return self.interact_required(url, "X 页面通常需要 JavaScript 渲染或登录态")

    @staticmethod
    def _extract_title(html: str) -> str:
        match = re.search(r"<title[^>]*>(.*?)</title>", html, flags=re.IGNORECASE | re.DOTALL)
        if not match:
            return ""
        return match.group(1).strip()


if __name__ == "__main__":
    adapter = BrowserAdapter()
    print(adapter.fetch_page("https://example.com"))
