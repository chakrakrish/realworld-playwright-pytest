"""Article journeys in the browser, starting from a saved signed-in session."""

import re

import pytest
from playwright.sync_api import Page, expect

from conduit.data import new_article
from conduit.pages import ArticlePage, EditorPage

pytestmark = pytest.mark.ui


@pytest.mark.smoke
def test_ui_a01_publish_article_and_check_api(signed_in_page: Page, api, ui_user):
    """Publish through the UI, then confirm the backend stored exactly what was typed."""
    a = new_article()
    EditorPage(signed_in_page).open().publish(a)

    art = ArticlePage(signed_in_page)
    expect(art.title).to_have_text(a.title)
    for tag in a.tags:
        expect(art.tag(tag)).to_be_visible()

    slug = signed_in_page.url.rstrip("/").split("/")[-1]
    stored = api.get_article(slug, ui_user.token).json()["article"]
    assert (stored["title"], stored["body"]) == (a.title, a.body)
    api.delete_article(ui_user.token, slug)


def test_ui_a02_article_created_by_api_renders(signed_in_page: Page, api, ui_user):
    """Seed through the API, check rendering in the UI: fast setup, focused assertion."""
    a = new_article()
    slug = api.create_article(ui_user.token, a).json()["article"]["slug"]
    signed_in_page.goto(f"/article/{slug}")
    art = ArticlePage(signed_in_page)
    expect(art.title).to_have_text(a.title)
    expect(art.body).to_contain_text(a.body)
    api.delete_article(ui_user.token, slug)


def test_ui_c01_comment_on_article(signed_in_page: Page, api, ui_user):
    slug = api.create_article(ui_user.token, new_article()).json()["article"]["slug"]
    signed_in_page.goto(f"/article/{slug}")
    art = ArticlePage(signed_in_page)
    art.post_comment("Looks good from automation")
    expect(art.comment("Looks good from automation")).to_be_visible()
    api.delete_article(ui_user.token, slug)


def test_ui_a03_author_can_delete_article(signed_in_page: Page, api, ui_user):
    slug = api.create_article(ui_user.token, new_article()).json()["article"]["slug"]
    signed_in_page.goto(f"/article/{slug}")
    ArticlePage(signed_in_page).delete()
    expect(signed_in_page).not_to_have_url(re.compile(rf"/article/{re.escape(slug)}$"))
    assert api.get_article(slug, ui_user.token).status == 404
