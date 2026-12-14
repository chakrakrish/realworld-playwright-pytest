from conduit.data import Article
from conduit.pages.base_page import BasePage


class EditorPage(BasePage):
    def open(self) -> "EditorPage":
        self.open_home()
        self.go_to("New Article")
        return self

    def publish(self, article: Article) -> None:
        self.page.get_by_placeholder("Article Title").fill(article.title)
        self.page.get_by_placeholder("What's this article about?").fill(article.description)
        self.page.get_by_placeholder("Write your article (in markdown)").fill(article.body)
        tags = self.page.get_by_placeholder("Enter tags")
        for tag in article.tags:
            tags.fill(tag)
            tags.press("Enter")
        self.page.get_by_role("button", name="Publish Article").click()
