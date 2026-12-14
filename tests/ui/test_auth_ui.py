"""Sign-in screens. These tests type credentials on purpose; every other UI test reuses a saved session."""

import pytest
from playwright.sync_api import Page, expect

from conduit.pages import LoginPage

pytestmark = pytest.mark.ui


@pytest.mark.smoke
def test_ui_l01_user_can_sign_in(page: Page, user):
    LoginPage(page).open().sign_in(user.email, user.password)
    expect(page.get_by_role("navigation").get_by_role("link", name=user.username)).to_be_visible()


def test_ui_l02_wrong_password_shows_an_error(page: Page, user):
    login = LoginPage(page).open()
    login.sign_in(user.email, user.password + "x")
    expect(login.error_messages.first).to_be_visible()
    expect(login.nav_link("Sign in")).to_be_visible()
