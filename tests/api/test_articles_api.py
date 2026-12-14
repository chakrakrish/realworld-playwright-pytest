"""Articles and comments API: create, read, update, delete, and who may do it."""

import pytest

from conduit.api import ConduitApi
from conduit.data import new_article, new_user
from conduit.settings import settings

pytestmark = pytest.mark.api


@pytest.fixture
def article(api: ConduitApi, user):
    a = new_article()
    resp = api.create_article(user.token, a)
    assert resp.status in (200, 201), resp.text()
    slug = resp.json()["article"]["slug"]
    api.wait_until_readable(slug, user.token)
    yield slug
    api.delete_article(user.token, slug)  # cleanup; a 404 here means the test already deleted it


@pytest.mark.smoke
def test_api_a01_create_article_returns_all_fields(api, user):
    a = new_article(tags=3)
    resp = api.create_article(user.token, a)
    assert resp.status in (200, 201), resp.text()
    got = resp.json()["article"]
    assert (got["title"], got["description"], got["body"]) == (a.title, a.description, a.body)
    assert sorted(got["tagList"]) == sorted(a.tags)
    assert got["author"]["username"] == user.username
    api.delete_article(user.token, got["slug"])


def test_api_a02_create_article_without_token_is_401(api):
    assert api.create_article(None, new_article()).status == 401


@pytest.mark.parametrize("missing", ["title", "description", "body"])
def test_api_a03_required_fields_are_validated(api, user, missing):
    a = new_article()
    setattr(a, missing, "")
    resp = api.create_article(user.token, a)
    assert resp.status == 422, resp.text()


def test_api_a04_author_can_update_article(api, user, article):
    resp = api.update_article(user.token, article, body="Updated body")
    assert resp.ok, resp.text()
    assert resp.json()["article"]["body"] == "Updated body"


def test_api_a05_other_user_cannot_update_or_delete(api, user, article):
    other = api.register_and_login(new_user(settings.password))
    # 401/403 on a shared backend; 404 on the hosted demo, where accounts cannot see each other's data
    upd = api.update_article(other.token, article, body="Hijacked")
    assert upd.status in (401, 403, 404), f"update by another user: {upd.status} {upd.text()}"
    dele = api.delete_article(other.token, article)
    assert dele.status in (401, 403, 404), f"delete by another user: {dele.status} {dele.text()}"
    # Whatever the status, the author's article must still be there and unchanged
    resp = api.get_article(article, user.token)
    after = f"update {upd.status}, delete {dele.status}"
    assert resp.ok, f"author read after: {resp.status} {resp.text()} ({after})"
    assert resp.json()["article"]["body"] != "Hijacked"


def test_api_a06_deleted_article_is_gone(api, user):
    slug = api.create_article(user.token, new_article()).json()["article"]["slug"]
    assert api.delete_article(user.token, slug).ok
    assert api.get_article(slug, user.token).status == 404


def test_api_a07_author_filter_lists_only_their_articles(api, user, article):
    resp = api.list_articles(user.token, author=user.username)
    assert resp.ok, resp.text()
    data = resp.json()
    assert data["articlesCount"] >= 1
    assert {a["author"]["username"] for a in data["articles"]} == {user.username}


def test_api_c01_comment_is_added_and_listed(api, user, article):
    resp = api.add_comment(user.token, article, "First automated comment")
    assert resp.status in (200, 201), resp.text()
    bodies = [c["body"] for c in api.list_comments(article, user.token).json()["comments"]]
    assert "First automated comment" in bodies
