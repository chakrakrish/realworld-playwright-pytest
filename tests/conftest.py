"""Shared fixtures.

- API fixtures create users and data in milliseconds, so UI tests start from a known state.
- The UI session is signed in once per run and saved as Playwright storage state;
  every UI test reuses it instead of typing credentials again (the same pattern
  used for SSO session reuse on enterprise apps).
"""

from collections.abc import Iterator
from pathlib import Path

import pytest
from playwright.sync_api import APIRequestContext, Browser, BrowserContext, Page, Playwright, expect

from conduit.api import ConduitApi
from conduit.data import User, new_user
from conduit.pages import LoginPage
from conduit.settings import settings

expect.set_options(timeout=settings.timeout_ms)


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args: dict) -> dict:
    return {**browser_context_args, "base_url": settings.ui_url}


@pytest.fixture(scope="session")
def api_request(playwright: Playwright) -> Iterator[APIRequestContext]:
    ctx = playwright.request.new_context(extra_http_headers={"Content-Type": "application/json"})
    yield ctx
    ctx.dispose()


@pytest.fixture(scope="session")
def api(api_request: APIRequestContext) -> ConduitApi:
    return ConduitApi(api_request, settings.api_url)


@pytest.fixture
def user(api: ConduitApi) -> User:
    """A fresh registered user with a token, unique to this test."""
    return api.register_and_login(new_user(settings.password))


@pytest.fixture(scope="session")
def ui_user(api: ConduitApi) -> User:
    """One user for the whole UI session, signed in once below."""
    return api.register_and_login(new_user(settings.password))


@pytest.fixture(scope="session")
def ui_storage_state(browser: Browser, ui_user: User, tmp_path_factory: pytest.TempPathFactory) -> Path:
    ctx = browser.new_context(base_url=settings.ui_url)
    page = ctx.new_page()
    LoginPage(page).open().sign_in(ui_user.email, ui_user.password)
    expect(page.get_by_role("navigation").get_by_role("link", name=ui_user.username)).to_be_visible()
    path = tmp_path_factory.mktemp("auth") / "state.json"
    ctx.storage_state(path=path)
    ctx.close()
    return path


@pytest.fixture
def signed_in_page(browser: Browser, ui_storage_state: Path) -> Iterator[Page]:
    ctx: BrowserContext = browser.new_context(base_url=settings.ui_url, storage_state=ui_storage_state)
    page = ctx.new_page()
    yield page
    ctx.close()
