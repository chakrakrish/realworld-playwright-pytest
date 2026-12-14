"""Thin client for the RealWorld (Conduit) REST API, built on Playwright's APIRequestContext.

Tests use it two ways: as the system under test (tests/api) and to set up data fast for UI tests,
so a UI test only drives the screens it is actually checking.
"""

from playwright.sync_api import APIRequestContext, APIResponse

from conduit.data import Article, User


class ConduitApi:
    def __init__(self, request: APIRequestContext, base_url: str):
        self._r = request
        self._base = base_url.rstrip("/")

    def _url(self, path: str) -> str:
        return f"{self._base}/{path.lstrip('/')}"

    @staticmethod
    def _auth(token: str | None) -> dict[str, str]:
        return {"Authorization": f"Token {token}"} if token else {}

    # users
    def register(self, user: User) -> APIResponse:
        return self._r.post(
            self._url("users"),
            data={"user": {"username": user.username, "email": user.email, "password": user.password}},
        )

    def login(self, email: str, password: str) -> APIResponse:
        return self._r.post(self._url("users/login"), data={"user": {"email": email, "password": password}})

    def current_user(self, token: str | None) -> APIResponse:
        return self._r.get(self._url("user"), headers=self._auth(token))

    def register_and_login(self, user: User) -> User:
        """Create a user and return it with its JWT. Raises with the response body if either call fails."""
        reg = self.register(user)
        assert reg.ok, f"register failed: {reg.status} {reg.text()}"
        user.token = reg.json()["user"]["token"]
        return user

    # articles
    def create_article(self, token: str, article: Article) -> APIResponse:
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

    def get_article(self, slug: str, token: str | None = None) -> APIResponse:
        return self._r.get(self._url(f"articles/{slug}"), headers=self._auth(token))

    def update_article(self, token: str, slug: str, **fields) -> APIResponse:
        return self._r.put(self._url(f"articles/{slug}"), headers=self._auth(token), data={"article": fields})

    def delete_article(self, token: str | None, slug: str) -> APIResponse:
        return self._r.delete(self._url(f"articles/{slug}"), headers=self._auth(token))

    def list_articles(self, token: str | None = None, **params) -> APIResponse:
        return self._r.get(self._url("articles"), headers=self._auth(token), params=params)

    # comments
    def add_comment(self, token: str, slug: str, body: str) -> APIResponse:
        return self._r.post(
            self._url(f"articles/{slug}/comments"),
            headers=self._auth(token),
            data={"comment": {"body": body}},
        )

    def list_comments(self, slug: str, token: str | None = None) -> APIResponse:
        return self._r.get(self._url(f"articles/{slug}/comments"), headers=self._auth(token))
