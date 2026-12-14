from playwright.sync_api import Locator, Page


class BasePage:
    """Shared navigation. Locators use roles, placeholders and visible text, never CSS paths,
    so tests survive styling changes and read like the screen a user sees."""

    def __init__(self, page: Page):
        self.page = page

    def nav_link(self, name: str) -> Locator:
        return self.page.get_by_role("navigation").get_by_role("link", name=name)

    def open_home(self) -> None:
        self.page.goto("/")

    def go_to(self, nav_name: str) -> None:
        self.nav_link(nav_name).click()

    @property
    def error_messages(self) -> Locator:
        return self.page.locator(".error-messages li")
