import allure
import pytest

from tests.api.assertions import (
    assert_note_matches_payload,
    assert_success_response,
)
from tests.api.response_helpers import get_note_data


@allure.feature("Notes API")
@allure.story("Создание заметки")
@allure.title("Создание заметки с категорией {category}")
@pytest.mark.api
@pytest.mark.parametrize("category", ["Home", "Work", "Personal"])
def test_user_can_create_note_with_allowed_category(
    authorized_client,
    note_payload,
    category,
):
    note_id = None
    with allure.step(f"Подготовить payload с категорией {category}"):
        payload = {
            **note_payload,
            "category": category,
        }

    try:
        with allure.step("Отправить POST /notes"):
            create_response = authorized_client.create_note(payload)

        with allure.step("Проверить успешный ответ создания заметки"):
            assert_success_response(create_response)

        with allure.step("Получить данные созданной заметки"):
            created_note = get_note_data(create_response)
            note_id = created_note["id"]

        with allure.step("Проверить поля созданной заметки"):
            assert note_id
            assert_note_matches_payload(created_note, payload)
    finally:
        if note_id:
            with allure.step("Удалить созданную заметку"):
                authorized_client.delete_note(note_id)
