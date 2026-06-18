import allure
import pytest


@allure.feature("Login UI")
@allure.story("Успешная авторизация")
@allure.title("Пользователь может войти через форму Test Login Page")
@pytest.mark.ui
def test_user_can_login_from_home_page(
    home_page,
    login_page,
    secure_page,
    login_credentials,
):
    with allure.step("Открыть сайт и перейти к форме логина"):
        home_page.open()
        home_page.go_to_test_login_page()
        login_page.should_be_opened()

    with allure.step("Авторизоваться валидным пользователем"):
        login_page.login_as(
            login_credentials["username"],
            login_credentials["password"],
        )

    with allure.step("Проверить успешный вход в защищенную область"):
        secure_page.should_show_success_alert()
        secure_page.should_show_logout()
