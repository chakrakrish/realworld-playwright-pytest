"""Run settings, read from environment variables so CI and local runs share one code path."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    ui_url: str = os.getenv("CONDUIT_UI_URL", "https://demo.realworld.show")
    api_url: str = os.getenv("CONDUIT_API_URL", "https://api.realworld.show/api")
    password: str = os.getenv("CONDUIT_TEST_PASSWORD", "Pw-for-tests-123")
    timeout_ms: int = int(os.getenv("CONDUIT_TIMEOUT_MS", "15000"))


settings = Settings()
