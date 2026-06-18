import allure
import pytest

from tests.api.assertions import (
    assert_note_matches_payload,
    assert_success_response,
)
from tests.api.response_helpers import get_note_data


@allure.feature("Notes API")
@allure.story("Обновление заметки")
@allure.title("Обновление созданной заметки")
@pytest.mark.api
def test_user_can_update_created_note(authorized_client, created_note):
    with allure.step("Подготовить payload для обновления заметки"):
        expected_payload = {
            "title": "Updated API test note",
            "description": "Updated by PUT request",
            "category": "Personal",
            "completed": True,
        }

    with allure.step("Отправить PUT /notes/{id}"):
        update_response = authorized_client.update_note(created_note["id"], expected_payload)

    with allure.step("Проверить успешный ответ обновления заметки"):
        assert_success_response(update_response)

    with allure.step("Отправить GET /notes/{id} для проверки сохранения изменений"):
        get_updated_response = authorized_client.get_note(created_note["id"])

    with allure.step("Проверить успешный ответ получения обновленной заметки"):
        assert_success_response(get_updated_response)

    with allure.step("Получить данные обновленной заметки из ответа GET"):
        updated_note_from_api = get_note_data(get_updated_response)

    with allure.step("Проверить сохраненные поля обновленной заметки"):
        assert_note_matches_payload(updated_note_from_api, expected_payload)
