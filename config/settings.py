import os
from dataclasses import dataclass
from pathlib import Path

# Load .env file if exists
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key, value)


@dataclass
class Settings:
    TELEGRAM_BOT_TOKEN: str
    FIRECRAWL_API_KEY: str | None
    COINGECKO_API_KEY: str | None
    REQUEST_TIMEOUT: int
    DEFAULT_OUTPUT_MODE: str
    USE_MOCK_FALLBACK: bool

    @property
    def has_firecrawl(self) -> bool:
        return bool(self.FIRECRAWL_API_KEY)

    @property
    def has_coingecko(self) -> bool:
        return bool(self.COINGECKO_API_KEY)

    def validate(self) -> list[str]:
        errors: list[str] = []
        if not self.TELEGRAM_BOT_TOKEN:
            errors.append("TELEGRAM_BOT_TOKEN 未设置")
        if self.REQUEST_TIMEOUT <= 0:
            errors.append("REQUEST_TIMEOUT 必须大于 0")
        if self.DEFAULT_OUTPUT_MODE not in {"brief", "normal", "deep"}:
            errors.append("DEFAULT_OUTPUT_MODE 仅支持 brief / normal / deep")
        return errors


def _get_bool_env(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _get_int_env(name: str, default: int) -> int:
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return int(value)
    except ValueError:
        return default


def get_settings() -> Settings:
    return Settings(
        TELEGRAM_BOT_TOKEN=os.getenv("TELEGRAM_BOT_TOKEN", "").strip(),
        FIRECRAWL_API_KEY=os.getenv("FIRECRAWL_API_KEY"),
        COINGECKO_API_KEY=os.getenv("COINGECKO_API_KEY"),
        REQUEST_TIMEOUT=_get_int_env("REQUEST_TIMEOUT", 30),
        DEFAULT_OUTPUT_MODE=os.getenv("DEFAULT_OUTPUT_MODE", "normal").strip().lower(),
        USE_MOCK_FALLBACK=_get_bool_env("USE_MOCK_FALLBACK", True),
    )


if __name__ == "__main__":
    settings = get_settings()
    print(settings)
    print("validate:", settings.validate())
