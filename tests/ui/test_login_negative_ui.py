import allure
import pytest


@allure.feature("Login UI")
@allure.story("Неуспешная авторизация")
@allure.title("Пользователь видит ошибку при неверном пароле")
@pytest.mark.ui
def test_user_cannot_login_with_invalid_password(
    home_page,
    login_page,
    login_credentials,
):
    with allure.step("Открыть сайт и перейти к форме логина"):
        home_page.open()
        home_page.go_to_test_login_page()
        login_page.should_be_opened()

    with allure.step("Авторизоваться с неверным паролем"):
        login_page.login_as(
            login_credentials["username"],
            "InvalidPassword123!",
        )

    with allure.step("Проверить ошибку и доступность формы логина"):
        login_page.should_show_invalid_password_alert()
        login_page.should_show_login_button()
