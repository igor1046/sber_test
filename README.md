# Тестовое задание: API и UI тесты

Проект содержит API- и UI-тесты для сайта [practice.expandtesting.com](https://practice.expandtesting.com/). Тесты написаны на Python, запускаются через `pytest`, используют `allure-pytest` для отчетов, `requests` для API и Playwright для UI.

## Установка

Для Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m playwright install chromium
```

Для macOS:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium
```

### Переменные Окружения

Создайте локальный файл `.env` по примеру `.env.example`:

```powershell
Copy-Item .env.example .env
```

В `.env` должны быть значения:

```env
BASE_URL=https://practice.expandtesting.com/notes/api
UI_BASE_URL=https://practice.expandtesting.com
LOGIN_USERNAME=practice
LOGIN_PASSWORD=SuperSecretPassword!
```

`BASE_URL` используется API-тестами. `UI_BASE_URL`, `LOGIN_USERNAME` и `LOGIN_PASSWORD` используются UI-тестом логина.

Креды для UI-теста публично указаны на странице [Test Login Page](https://practice.expandtesting.com/login): username `practice`, password `SuperSecretPassword!`. В коде они не хранятся, а читаются из `.env`; сам `.env` добавлен в `.gitignore`.

### Установка Allure CLI

`allure-pytest` только генерирует результаты тестов. Чтобы открыть HTML-отчет командой `allure serve`, отдельно нужен Allure CLI.

Вариант через Scoop:

```powershell
scoop install allure
allure --version
```

Вариант через Chocolatey:

```powershell
choco install allure-commandline
allure --version
```

Также Allure CLI можно скачать из официальных релизов, распаковать архив и добавить папку `bin` в `PATH`: [github.com/allure-framework/allure2/releases](https://github.com/allure-framework/allure2/releases).

## Запуск Тестов

Запустить все тесты:

```powershell
python -m pytest -v
```

Запустить только API-тесты:

```powershell
pytest -m api tests/api -v
```

Запустить только UI-тесты:

```powershell
pytest -m ui tests/ui -v
```

Запустить UI-тесты с сохранением Playwright trace zip для каждого теста:

```powershell
pytest -m ui tests/ui -v --alluredir=allure-results
```

По умолчанию `UI_TRACE=always`: trace zip сохраняется для каждого UI-теста. Также доступны значения `on-failure` и `off`.

Запустить все тесты с Allure results:

```powershell
python -m pytest -v --alluredir=allure-results
```

Открыть Allure-отчет:

```powershell
allure serve allure-results
```

Для команды `allure serve` должен быть установлен Allure CLI.

Открыть Playwright trace zip локально:

```powershell
python -m playwright show-trace test-results/traces/<trace>.zip
```

Trace zip также можно открыть через [trace.playwright.dev](https://trace.playwright.dev). В Trace Viewer доступны timeline выполнения, действия браузера, DOM-снимки, консоль и сетевые запросы в каждый момент теста.

## Структура

- `api_client/client.py` — небольшой `requests`-клиент для работы с Notes API.
- `tests/api/` — API-тесты создания, получения и обновления заметок.
- `pages/` — Page Object модели для UI-сценария логина.
- `tests/ui/` — UI-тесты и Playwright фикстуры.
- `.env.example` — пример переменных окружения для локального запуска.
- `endpoints.json` — описание API-контрактов Notes API.

## API-Тесты

API-тесты работают с Notes API. Для каждого теста фикстура `authorized_client` регистрирует нового пользователя, логинится, сохраняет `x-auth-token` в сессии клиента и после теста удаляет аккаунт.

Перед проверкой бизнес-логики ответы с заметкой проходят контрактную валидацию через Pydantic-схемы `NoteResponse` и `Note`: проверяются обязательные поля, типы, допустимые категории и формат дат. После этого тесты сравнивают данные ответа с отправленным payload.

### Методы `NotesApiClient`

`register_user(user)` отправляет `POST /users/register`.

Контракт входных данных:

```python
{
    "name": "API Test User",
    "email": "api-test-12345@example.com",
    "password": "Password123!",
}
```

Ожидаемый успешный статус: `201`.

`login(email, password)` отправляет `POST /users/login`.

Контракт входных данных:

```python
{
    "email": "api-test-12345@example.com",
    "password": "Password123!",
}
```

Ожидаемый успешный статус: `200`. Из ответа берется `data.token`, который затем передается в `set_auth_token(token)`.

`set_auth_token(token)` добавляет заголовок `x-auth-token` в общую HTTP-сессию. После этого методы заметок выполняются от имени авторизованного пользователя.

`delete_account()` отправляет `DELETE /users/delete-account`. Используется в фиктуре, чтобы удалить временного пользователя после теста.

`create_note(payload)` отправляет `POST /notes`.

Контракт входных данных:

```python
{
    "title": "API test note",
    "description": "Created before test",
    "category": "Work",
}
```

Допустимые категории в тестах: `Home`, `Work`, `Personal`. Ожидаемый успешный статус: `200`.

`get_note(note_id)` отправляет `GET /notes/{note_id}` и возвращает заметку по id. В тестах проверяется, что id и поля заметки совпадают с созданными данными.

`update_note(note_id, payload)` отправляет `PUT /notes/{note_id}`.

Контракт входных данных:

```python
{
    "title": "Updated API test note",
    "description": "Updated by PUT request",
    "category": "Personal",
    "completed": True,
}
```

Перед отправкой `completed` преобразуется в строку `true` или `false`, потому что API ожидает form-data значения.

`delete_note(note_id)` отправляет `DELETE /notes/{note_id}`. Используется для очистки созданных тестовых заметок.

### Логирование API-Вызовов

`NotesApiClient` сохраняет историю запросов и ответов в `interactions`. Если API-тест падает, `tests/api/conftest.py` прикладывает эту историю к Allure как `api_interactions.json`.

Чувствительные поля `password`, `token` и `x-auth-token` маскируются перед добавлением в отчет.

## UI-Тест Логина

UI-тесты проверяют позитивный и негативный сценарий логина:

1. Открыть главную страницу `practice.expandtesting.com`.
2. Найти карточку `Test Login Page`.
3. Нажать ссылку `Try it out` внутри этой карточки.
4. Проверить, что видна форма логина.
5. Заполнить форму валидными или невалидными учетными данными.
6. Нажать `Login`.
7. Для успешного входа проверить алерт `You logged into a secure area!` и кнопку `Logout`.
8. Для неверного пароля проверить алерт `Your password is invalid!` и кнопку `Login`.

### Page Object Подход

`BasePage` хранит общую `page` и `base_url`, а также метод открытия базового URL.

`HomePage` отвечает за главную страницу. Алгоритм поиска элемента:

- сначала находится карточка с CSS-классом `.card`, в которой есть текст `Test Login Page`;
- затем внутри найденной карточки ищется ссылка с ролью `link` и именем `Try it out`;
- это ограничивает поиск нужной карточкой и не кликает по первой случайной ссылке `Try it out` на странице.

`LoginPage` отвечает за форму логина.

`SecurePage` отвечает за проверки после успешного логина:

В UI-тесте проверяется видимое поведение страницы: форма логина, success alert и кнопка Logout.

### Playwright фикстура

В `tests/ui/conftest.py` определена собственная фикстура `page`. Она запускает Chromium в headed-режиме, создает новый контекст и новую страницу для каждого теста:

Если UI-тест падает, скриншот страницы прикладывается к Allure-отчету. Playwright tracing включается переменной `UI_TRACE`; сохраненные zip-файлы складываются в `test-results/traces/` и прикладываются к Allure как `playwright-trace.zip`.

## Маркеры Pytest

В `pytest.ini` зарегистрированы маркеры:

- `api` — API-тесты Notes API.
- `ui` — UI-тесты, которые запускают браузер через Playwright.

Это позволяет запускать нужный слой тестов отдельно и не смешивать быстрые API-проверки с браузерными сценариями.


