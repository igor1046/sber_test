import allure
from playwright.sync_api import Page


class BasePage:
    """Базовый класс для общей логики Page Object."""

    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url.rstrip("/")

    def open(self):
        """Открывает базовый URL и ожидает загрузку DOM."""
        self.page.goto(self.base_url, wait_until="domcontentloaded")

    def attach_screenshot(self, name: str):
        """Прикладывает текущий скриншот браузера к Allure-отчету."""
        allure.attach(
            self.page.screenshot(full_page=True),
            name=name,
            attachment_type=allure.attachment_type.PNG,
        )
