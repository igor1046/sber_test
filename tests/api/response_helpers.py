from tests.api.schemas import NoteResponse


def get_note_data(response):
    """Валидирует успешный ответ с заметкой и возвращает данные заметки."""
    note_response = NoteResponse.model_validate(response.json())
    return note_response.data.model_dump(mode="python")
