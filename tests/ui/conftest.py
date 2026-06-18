import os

import allure
import pytest
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

from pages.home_page import HomePage
from pages.login_page import LoginPage
from pages.secure_page import SecurePage


DEFAULT_UI_BASE_URL = "https://practice.expandtesting.com"
UI_DEFAULT_TIMEOUT_MS = 10000


load_dotenv()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Прикладывает скриншот браузера к Allure, если UI-тест упал."""
    outcome = yield
    report = outcome.get_result()

    if report.failed:
        page = item.funcargs.get("page")
        if page:
            try:
                allure.attach(
                    page.screenshot(full_page=True),
                    name="failure_screenshot.png",
                    attachment_type=allure.attachment_type.PNG,
                )
            except Exception:
                pass


@pytest.fixture
def ui_base_url():
    return os.getenv("UI_BASE_URL", DEFAULT_UI_BASE_URL).rstrip("/")


@pytest.fixture(scope="function")
def page():
    """Основная фикстура для Playwright — возвращает страницу."""
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        page.set_default_timeout(UI_DEFAULT_TIMEOUT_MS)

        yield page

        context.close()
        browser.close()


@pytest.fixture
def login_credentials():
    return {
        "username": get_required_env("LOGIN_USERNAME"),
        "password": get_required_env("LOGIN_PASSWORD"),
    }


def get_required_env(name: str):
    value = os.getenv(name)
    assert value, f"Не задана переменная окружения {name}. Заполните .env по .env.example."
    return value


@pytest.fixture
def home_page(page, ui_base_url):
    return HomePage(page, ui_base_url)


@pytest.fixture
def login_page(page, ui_base_url):
    return LoginPage(page, ui_base_url)


@pytest.fixture
def secure_page(page, ui_base_url):
    return SecurePage(page, ui_base_url)
