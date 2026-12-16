import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from utils.data_helper import CardData


class PaymentPage:
    CARD_NUMBER_INPUT = (By.XPATH, "//span[text()='Номер карты']/following-sibling::span//input")
    MONTH_INPUT = (By.XPATH, "//span[text()='Месяц']/following-sibling::span//input")
    YEAR_INPUT = (By.XPATH, "//span[text()='Год']/following-sibling::span//input")
    HOLDER_INPUT = (By.XPATH, "//span[text()='Владелец']/following-sibling::span//input")
    CVC_INPUT = (By.XPATH, "//span[text()='CVC/CVV']/following-sibling::span//input")
    CONTINUE_BUTTON = (By.XPATH, "//button[.//span[text()='Продолжить']]")

    SUCCESS_NOTIFICATION = (By.CSS_SELECTOR, ".notification_status_ok .notification__content")
    ERROR_NOTIFICATION = (By.CSS_SELECTOR, ".notification_status_error .notification__content")
    INPUT_SUB_ERRORS = (By.CSS_SELECTOR, ".input_invalid .input__sub")

    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 15)

    @allure.step("Заполнить форму данными карты")
    def fill_form(self, card: CardData):
        self.driver.find_element(*self.CARD_NUMBER_INPUT).send_keys(card.number)
        self.driver.find_element(*self.MONTH_INPUT).send_keys(card.month)
        self.driver.find_element(*self.YEAR_INPUT).send_keys(card.year)
        self.driver.find_element(*self.HOLDER_INPUT).send_keys(card.holder)
        self.driver.find_element(*self.CVC_INPUT).send_keys(card.cvc)

    @allure.step("Нажать кнопку «Продолжить»")
    def submit(self):
        self.driver.find_element(*self.CONTINUE_BUTTON).click()

    @allure.step("Проверить появление уведомления об успешной оплате")
    def should_show_success_notification(self):
        el = self.wait.until(EC.visibility_of_element_located(self.SUCCESS_NOTIFICATION))
        assert "Операция одобрена Банком" in el.text

    @allure.step("Проверить появление уведомления об отказе банка")
    def should_show_error_notification(self):
        el = self.wait.until(EC.visibility_of_element_located(self.ERROR_NOTIFICATION))
        assert "Ошибка! Банк отказал в проведении операции" in el.text

    @allure.step("Получить тексты ошибок валидации под полями")
    def get_validation_errors(self) -> list[str]:
        elements = self.driver.find_elements(*self.INPUT_SUB_ERRORS)
        return [el.text for el in elements if el.is_displayed()]

    @allure.step("Получить текст ошибки валидации для поля «{field_name}»")
    def get_field_error(self, field_name: str) -> str | None:
        locator = (
            By.XPATH,
            f"//span[text()='{field_name}']/ancestor::span[contains(@class, 'input')]//span[contains(@class, 'input__sub')]",
        )
        elements = self.driver.find_elements(*locator)
        for el in elements:
            if el.is_displayed():
                return el.text
        return None
