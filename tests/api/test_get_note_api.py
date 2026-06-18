import allure
import pytest

from tests.api.assertions import (
    assert_note_matches_payload,
    assert_success_response,
)
from tests.api.response_helpers import get_note_data


@allure.feature("Notes API")
@allure.story("Получение заметки")
@allure.title("Получение созданной заметки по id")
@pytest.mark.api
def test_user_can_get_created_note(authorized_client, created_note):
    with allure.step("Отправить GET /notes/{id}"):
        get_created_response = authorized_client.get_note(created_note["id"])

    with allure.step("Проверить успешный ответ получения заметки"):
        assert_success_response(get_created_response)

    with allure.step("Получить данные заметки из ответа"):
        created_note_from_api = get_note_data(get_created_response)

    with allure.step("Проверить поля полученной заметки"):
        assert created_note_from_api["id"] == created_note["id"]
        assert_note_matches_payload(created_note_from_api, created_note)
