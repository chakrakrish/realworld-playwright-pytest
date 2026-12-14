"""Users and authentication API. Test IDs map to docs/test-cases.md."""

import pytest

from conduit.data import new_user
from conduit.settings import settings

pytestmark = pytest.mark.api


@pytest.mark.smoke
def test_api_u01_register_returns_token_and_profile(api):
    u = new_user(settings.password)
    resp = api.register(u)
    assert resp.status in (200, 201), resp.text()
    body = resp.json()["user"]
    assert body["username"] == u.username
    assert body["email"] == u.email
    assert body["token"]


@pytest.mark.smoke
def test_api_u03_login_with_valid_credentials(api, user):
    resp = api.login(user.email, user.password)
    assert resp.ok, resp.text()
    assert resp.json()["user"]["token"]


@pytest.mark.parametrize("field", ["email", "password"])
def test_api_u04_login_with_wrong_credentials_fails(api, user, field):
    email = "nobody_" + user.email if field == "email" else user.email
    password = user.password + "x" if field == "password" else user.password
    resp = api.login(email, password)
    assert resp.status in (401, 403, 422), resp.text()


def test_api_u05_current_user_needs_token(api, user):
    assert api.current_user(user.token).json()["user"]["username"] == user.username
    assert api.current_user(None).status == 401
    assert api.current_user("not-a-real-token").status == 401
