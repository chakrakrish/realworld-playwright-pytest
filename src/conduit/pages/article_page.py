from playwright.sync_api import Locator

from conduit.pages.base_page import BasePage


class ArticlePage(BasePage):
    @property
    def title(self) -> Locator:
        return self.page.get_by_role("heading", level=1)

    @property
    def body(self) -> Locator:
        return self.page.locator(".article-content")

    def tag(self, name: str) -> Locator:
        return self.page.locator(".tag-list").get_by_text(name, exact=True)

    def post_comment(self, text: str) -> None:
        self.page.get_by_placeholder("Write a comment...").fill(text)
        self.page.get_by_role("button", name="Post Comment").click()

    def comment(self, text: str) -> Locator:
        return self.page.locator(".card .card-text").get_by_text(text, exact=True)

    def delete(self) -> None:
        self.page.get_by_role("button", name="Delete Article").first.click()
