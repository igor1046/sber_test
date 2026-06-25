import os
import re
from pathlib import Path

import allure
import pytest
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

from pages.home_page import HomePage
from pages.login_page import LoginPage
from pages.secure_page import SecurePage


DEFAULT_UI_BASE_URL = "https://practice.expandtesting.com"
UI_DEFAULT_TIMEOUT_MS = 10000
UI_TRACE_DEFAULT_MODE = "always"
UI_TRACE_MODES = {"off", "on-failure", "always"}
UI_TRACE_DIR = Path("test-results") / "traces"


load_dotenv()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Сохраняет статус теста и прикладывает скриншот, если UI-тест упал."""
    outcome = yield
    report = outcome.get_result()

    if report.failed:
        item._ui_test_failed = True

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
def page(request):
    """Основная фикстура для Playwright — возвращает страницу."""
    trace_mode = get_ui_trace_mode()
    trace_enabled = trace_mode != "off"
    trace_path = get_trace_path(request.node.nodeid)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=False)
        context = browser.new_context()
        if trace_enabled:
            context.tracing.start(screenshots=True, snapshots=True, sources=True)
        page = context.new_page()

        page.set_default_timeout(UI_DEFAULT_TIMEOUT_MS)

        try:
            yield page
        finally:
            try:
                if trace_enabled:
                    save_trace = trace_mode == "always" or getattr(
                        request.node,
                        "_ui_test_failed",
                        False,
                    )
                    if save_trace:
                        trace_path.parent.mkdir(parents=True, exist_ok=True)
                        context.tracing.stop(path=str(trace_path))
                        allure.attach.file(
                            str(trace_path),
                            name="playwright-trace.zip",
                            extension="zip",
                        )
                    else:
                        context.tracing.stop()
            finally:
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


def get_ui_trace_mode():
    trace_mode = os.getenv("UI_TRACE", UI_TRACE_DEFAULT_MODE).strip().lower()
    assert trace_mode in UI_TRACE_MODES, (
        "UI_TRACE должен быть одним из значений: "
        f"{', '.join(sorted(UI_TRACE_MODES))}."
    )
    return trace_mode


def get_trace_path(nodeid: str):
    safe_nodeid = re.sub(r"[^A-Za-z0-9_.-]+", "_", nodeid).strip("_")
    return UI_TRACE_DIR / f"{safe_nodeid}.zip"


@pytest.fixture
def home_page(page, ui_base_url):
    return HomePage(page, ui_base_url)


@pytest.fixture
def login_page(page, ui_base_url):
    return LoginPage(page, ui_base_url)


@pytest.fixture
def secure_page(page, ui_base_url):
    return SecurePage(page, ui_base_url)
