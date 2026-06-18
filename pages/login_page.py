import allure
from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class LoginPage(BasePage):
    """Page Object страницы с формой логина."""

    def __init__(self, page: Page, base_url: str):
        super().__init__(page, base_url)
        self.username_input = page.get_by_label("Username")
        self.password_input = page.get_by_label("Password")
        self.login_button = page.get_by_role("button", name="Login")
        self.invalid_password_alert = page.get_by_text("Your password is invalid!")

    def should_be_opened(self):
        with allure.step("Проверить, что открыта форма логина"):
            expect(self.username_input).to_be_visible()
            expect(self.password_input).to_be_visible()
            expect(self.login_button).to_be_enabled()

    def login_as(self, username: str, password: str):
        with allure.step("Заполнить форму логина и отправить"):
            self.username_input.fill(username)
            self.password_input.fill(password)
            self.login_button.click()

    def should_show_invalid_password_alert(self):
        with allure.step("Проверить alert о неверном пароле"):
            expect(self.invalid_password_alert).to_be_visible()

    def should_show_login_button(self):
        with allure.step("Проверить, что кнопка Login остается видимой"):
            expect(self.login_button).to_be_visible()
