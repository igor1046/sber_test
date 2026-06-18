import json
import os
import random

import allure
import pytest

from api_client.client import NotesApiClient
from tests.api.response_helpers import get_note_data


BASE_URL = os.getenv(
    "BASE_URL",
    "https://practice.expandtesting.com/notes/api",
).rstrip("/")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Прикладывает историю API-вызовов в Allure, если тест упал."""
    outcome = yield
    report = outcome.get_result()

    if report.failed:
        client = item.funcargs.get("authorized_client") or getattr(
            item,
            "_api_client",
            None,
        )
        if client and client.interactions:
            allure.attach(
                json.dumps(client.interactions, indent=2, ensure_ascii=False),
                name="api_interactions.json",
                attachment_type=allure.attachment_type.JSON,
            )


@pytest.fixture
def authorized_client(request):
    """Регистрирует, авторизует пользователя и удаляет его после теста."""
    with allure.step("Создать API-клиент"):
        client = NotesApiClient(BASE_URL)
        request.node._api_client = client

    user = {
        "name": "API Test User",
        "email": f"api-test-{random.randint(10000, 99999)}@example.com",
        "password": "Password123!",
    }

    with allure.step("Зарегистрировать тестового пользователя"):
        register_response = client.register_user(user)
        assert register_response.status_code == 201, register_response.text

    with allure.step("Авторизоваться тестовым пользователем"):
        login_response = client.login(user["email"], user["password"])
        assert login_response.status_code == 200, login_response.text

    with allure.step("Сохранить токен авторизации в API-клиенте"):
        token = login_response.json()["data"]["token"]
        client.set_auth_token(token)

    yield client

    with allure.step("Удалить тестового пользователя"):
        client.delete_account()


@pytest.fixture
def note_payload():
    """Возвращает базовые данные для создания заметки."""
    return {
        "title": "API test note",
        "description": "Created before test",
        "category": "Work",
    }


@pytest.fixture
def created_note(authorized_client, note_payload):
    """Создает заметку перед тестом и удаляет ее после теста."""
    with allure.step("Создать заметку для теста"):
        create_note_response = authorized_client.create_note(note_payload)
        assert create_note_response.status_code == 200, create_note_response.text

        note = get_note_data(create_note_response)
        note_id = note["id"]

    yield note

    with allure.step("Удалить заметку после теста"):
        authorized_client.delete_note(note_id)
