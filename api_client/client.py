import requests


SENSITIVE_FIELDS = {"password", "token", "x-auth-token"}


class NotesApiClient:
    """Небольшой requests-клиент для работы с Notes."""

    def __init__(self, base_url):
        """Инициализирует переиспользуемую HTTP-сессию для базового URL."""
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({"Accept": "application/json"})
        self.last_interaction = None
        self.interactions = []

    def register_user(self, user):
        """Регистрирует нового пользователя."""
        return self._request("POST", "/users/register", data=user)

    def login(self, email, password):
        """Авторизует пользователя по email и паролю."""
        return self._request(
            "POST",
            "/users/login",
            data={"email": email, "password": password},
        )

    def set_auth_token(self, token):
        """Сохраняет токен авторизации в заголовках сессии."""
        self.session.headers.update({"x-auth-token": token})

    def delete_account(self):
        """Удаляет аккаунт текущего авторизованного пользователя."""
        return self._request("DELETE", "/users/delete-account")

    def create_note(self, payload):
        """Создает заметку."""
        return self._request(
            "POST",
            "/notes",
            data=payload,
        )

    def get_note(self, note_id):
        """Получает заметку по id."""
        return self._request("GET", f"/notes/{note_id}")

    def update_note(self, note_id, payload):
        """Обновляет все редактируемые поля заметки по id."""
        request_payload = {
            **payload,
            "completed": str(payload["completed"]).lower(),
        }

        return self._request(
            "PUT",
            f"/notes/{note_id}",
            data=request_payload,
        )

    def delete_note(self, note_id):
        """Удаляет заметку по id."""
        return self._request("DELETE", f"/notes/{note_id}")

    def _request(self, method, path, **kwargs):
        """Отправляет запрос и сохраняет безопасные детали для отчета."""
        url = f"{self.base_url}{path}"
        response = self.session.request(method, url, **kwargs)
        interaction = {
            "request": {
                "method": method,
                "url": url,
                "data": _redact(kwargs.get("data")),
            },
            "response": {
                "status_code": response.status_code,
                "body": _response_body(response),
            },
        }
        self.last_interaction = interaction
        self.interactions.append(interaction)
        return response


def _response_body(response):
    """Возвращает тело ответа как JSON, если возможно, иначе как текст."""
    try:
        return _redact(response.json())
    except ValueError:
        return response.text


def _redact(value):
    """Маскирует чувствительные значения перед добавлением в отчет."""
    if isinstance(value, dict):
        return {
            key: "***" if key.lower() in SENSITIVE_FIELDS else _redact(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [_redact(item) for item in value]
    return value
