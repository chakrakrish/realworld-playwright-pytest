from conduit.pages.base_page import BasePage


class LoginPage(BasePage):
    def open(self) -> "LoginPage":
        self.open_home()
        self.go_to("Sign in")
        return self

    def sign_in(self, email: str, password: str) -> None:
        self.page.get_by_placeholder("Email").fill(email)
        self.page.get_by_placeholder("Password").fill(password)
        self.page.get_by_role("button", name="Sign in").click()
