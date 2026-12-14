"""Thin client for the RealWorld (Conduit) REST API, built on Playwright's APIRequestContext.

Tests use it two ways: as the system under test (tests/api) and to set up data fast for UI tests,
so a UI test only drives the screens it is actually checking.
"""

import json
import time
from dataclasses import dataclass
from typing import Any

from playwright.sync_api import Playwright

from conduit.data import Article, User


@dataclass(frozen=True)
class ApiResponse:
    """A response already read into memory, so it outlives the request context that fetched it."""

    url: str
    status: int
    body: str

    @property
    def ok(self) -> bool:
        return 200 <= self.status < 300

    def text(self) -> str:
        return self.body

    def json(self) -> Any:
        return json.loads(self.body)


class _Requests:
    """Sends each call from a fresh request context.

    A shared context keeps cookies, and the API would then treat later calls as whichever user
    registered last. One context per call means the token in the header is the only identity.
    Calls that hit the demo's rate limit (HTTP 429) back off and retry.
    """

    RETRIES = 4

    def __init__(self, playwright: Playwright):
        self._pw = playwright

    def _send(self, method: str, url: str, **kwargs: Any) -> ApiResponse:
        for attempt in range(self.RETRIES + 1):
            ctx = self._pw.request.new_context(extra_http_headers={"Content-Type": "application/json"})
            try:
                resp = ctx.fetch(url, method=method, **kwargs)
                result = ApiResponse(resp.url, resp.status, resp.text())
            finally:
                ctx.dispose()
            if result.status != 429 or attempt == self.RETRIES:
                return result
            time.sleep(2**attempt)
        return result

    def get(self, url: str, **kwargs: Any) -> ApiResponse:
        return self._send("GET", url, **kwargs)

    def post(self, url: str, **kwargs: Any) -> ApiResponse:
        return self._send("POST", url, **kwargs)

    def put(self, url: str, **kwargs: Any) -> ApiResponse:
        return self._send("PUT", url, **kwargs)

    def delete(self, url: str, **kwargs: Any) -> ApiResponse:
        return self._send("DELETE", url, **kwargs)


class ConduitApi:
    def __init__(self, playwright: Playwright, base_url: str):
        self._r = _Requests(playwright)
        self._base = base_url.rstrip("/")

    def _url(self, path: str) -> str:
        return f"{self._base}/{path.lstrip('/')}"

    @staticmethod
    def _auth(token: str | None) -> dict[str, str]:
        return {"Authorization": f"Token {token}"} if token else {}

    # users
    def register(self, user: User) -> ApiResponse:
        return self._r.post(
            self._url("users"),
            data={"user": {"username": user.username, "email": user.email, "password": user.password}},
        )

    def login(self, email: str, password: str) -> ApiResponse:
        return self._r.post(self._url("users/login"), data={"user": {"email": email, "password": password}})

    def current_user(self, token: str | None) -> ApiResponse:
        return self._r.get(self._url("user"), headers=self._auth(token))

    def register_and_login(self, user: User) -> User:
        """Create a user and return it with its JWT. Raises with the response body if either call fails."""
        reg = self.register(user)
        assert reg.ok, f"register failed: {reg.status} {reg.text()}"
        user.token = reg.json()["user"]["token"]
        return user

    # articles
    def create_article(self, token: str, article: Article) -> ApiResponse:
        return self._r.post(
            self._url("articles"),
            headers=self._auth(token),
            data={
                "article": {
                    "title": article.title,
                    "description": article.description,
                    "body": article.body,
                    "tagList": article.tags,
                }
            },
        )

    def get_article(self, slug: str, token: str | None = None) -> ApiResponse:
        return self._r.get(self._url(f"articles/{slug}"), headers=self._auth(token))

    def wait_until_readable(self, slug: str, token: str, timeout_s: float = 10.0) -> None:
        """The hosted demo can lag between a write and the next read; wait until the author can read it."""
        deadline = time.monotonic() + timeout_s
        while True:
            resp = self.get_article(slug, token)
            if resp.ok:
                return
            if time.monotonic() > deadline:
                detail = f"{resp.status} {resp.text()}"
                raise AssertionError(f"article {slug} not readable after {timeout_s}s: {detail}")
            time.sleep(0.5)

    def update_article(self, token: str, slug: str, **fields) -> ApiResponse:
        return self._r.put(self._url(f"articles/{slug}"), headers=self._auth(token), data={"article": fields})

    def delete_article(self, token: str | None, slug: str) -> ApiResponse:
        return self._r.delete(self._url(f"articles/{slug}"), headers=self._auth(token))

    def list_articles(self, token: str | None = None, **params) -> ApiResponse:
        return self._r.get(self._url("articles"), headers=self._auth(token), params=params)

    # comments
    def add_comment(self, token: str, slug: str, body: str) -> ApiResponse:
        return self._r.post(
            self._url(f"articles/{slug}/comments"),
            headers=self._auth(token),
            data={"comment": {"body": body}},
        )

    def list_comments(self, slug: str, token: str | None = None) -> ApiResponse:
        return self._r.get(self._url(f"articles/{slug}/comments"), headers=self._auth(token))
