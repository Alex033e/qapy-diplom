import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


class MainPage:
    BUY_BUTTON = (By.XPATH, "//button[.//span[text()='Купить']]")
    CREDIT_BUTTON = (By.XPATH, "//button[.//span[text()='Купить в кредит']]")
    PAYMENT_HEADING = (By.XPATH, "//h3[text()='Оплата по карте']")
    CREDIT_HEADING = (By.XPATH, "//h3[text()='Кредит по данным карты']")

    def __init__(self, driver: WebDriver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 10)

    @allure.step("Открыть главную страницу сервиса")
    def open(self, url: str = "http://localhost:8080/"):
        self.driver.get(url)
        self.wait.until(EC.visibility_of_element_located(self.BUY_BUTTON))

    @allure.step("Выбрать оплату по дебетовой карте («Купить»)")
    def click_buy(self):
        self.wait.until(EC.element_to_be_clickable(self.BUY_BUTTON)).click()
        self.wait.until(EC.visibility_of_element_located(self.PAYMENT_HEADING))

    @allure.step("Выбрать покупку в кредит («Купить в кредит»)")
    def click_buy_in_credit(self):
        self.wait.until(EC.element_to_be_clickable(self.CREDIT_BUTTON)).click()
        self.wait.until(EC.visibility_of_element_located(self.CREDIT_HEADING))
