import allure
from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class SecurePage(BasePage):
    """Страница, которая открывается после успешного логина."""

    def __init__(self, page: Page, base_url: str):
        super().__init__(page, base_url)
        self.success_alert = page.get_by_text("You logged into a secure area!")
        self.logout_button = page.get_by_role("link", name="Logout")

    def should_show_success_alert(self):
        with allure.step("Проверить успешный alert после логина"):
            expect(self.success_alert).to_be_visible()

    def should_show_logout(self):
        with allure.step("Проверить, что видна кнопка Logout"):
            expect(self.logout_button).to_be_visible()
