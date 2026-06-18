import allure
from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class HomePage(BasePage):
    """Главная страница тестового сайта."""

    def __init__(self, page: Page, base_url: str):
        super().__init__(page, base_url)
        self.login_page_card = page.locator(".card").filter(
            has_text="Test Login Page",
        ).first
        self.login_page_link = self.login_page_card.get_by_role(
            "link",
            name="Try it out",
        )

    def open(self):
        with allure.step("Открыть главную страницу Practice Testing"):
            super().open()

    def go_to_test_login_page(self):
        with allure.step("Перейти на страницу Test Login Page"):
            expect(self.login_page_card).to_be_visible()
            self.login_page_link.click()
