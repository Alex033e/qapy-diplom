import allure
import pytest
from pages.main_page import MainPage
from pages.payment_page import PaymentPage
from utils.data_helper import CardData, DataHelper


def open_form(driver, payment_type: str) -> PaymentPage:
    main_page = MainPage(driver)
    main_page.open()
    if payment_type == "buy":
        main_page.click_buy()
    else:
        main_page.click_buy_in_credit()
    return PaymentPage(driver)


@allure.feature("Покупка тура «Путешествие дня»")
class TestTourPurchase:

    # --- 1. Позитивные сценарии ---

    @allure.title("Оплата по дебетовой карте со статусом APPROVED")
    def test_buy_approved_card(self, driver, db):
        payment_page = open_form(driver, "buy")
        payment_page.fill_form(DataHelper.get_approved_card_data())
        payment_page.submit()

        payment_page.should_show_success_notification()
        assert db.get_payment_status() == "APPROVED"
        assert db.get_orders_count() == 1

    @allure.title("Оплата по дебетовой карте со статусом DECLINED")
    def test_buy_declined_card(self, driver, db):
        payment_page = open_form(driver, "buy")
        payment_page.fill_form(DataHelper.get_declined_card_data())
        payment_page.submit()

        payment_page.should_show_error_notification()
        assert db.get_payment_status() == "DECLINED"

    @allure.title("Покупка в кредит по карте со статусом APPROVED")
    def test_credit_approved_card(self, driver, db):
        payment_page = open_form(driver, "credit")
        payment_page.fill_form(DataHelper.get_approved_card_data())
        payment_page.submit()

        payment_page.should_show_success_notification()
        assert db.get_credit_status() == "APPROVED"
        assert db.get_orders_count() == 1

    @allure.title("Покупка в кредит по карте со статусом DECLINED")
    def test_credit_declined_card(self, driver, db):
        payment_page = open_form(driver, "credit")
        payment_page.fill_form(DataHelper.get_declined_card_data())
        payment_page.submit()

        payment_page.should_show_error_notification()
        assert db.get_credit_status() == "DECLINED"

    @pytest.mark.parametrize("payment_type", ["buy", "credit"])
    @allure.title("Граничные значения: текущий месяц и текущий год ({payment_type})")
    def test_current_month_and_year(self, driver, db, payment_type):
        card = CardData(
            number=DataHelper.APPROVED_CARD,
            month=DataHelper.get_current_month(),
            year=DataHelper.get_current_year(),
            holder=DataHelper.get_valid_holder(),
            cvc=DataHelper.get_valid_cvc(),
        )
        payment_page = open_form(driver, payment_type)
        payment_page.fill_form(card)
        payment_page.submit()

        payment_page.should_show_success_notification()
        assert db.get_orders_count() == 1

    # --- 2. Негативные сценарии ---

    @pytest.mark.parametrize("payment_type", ["buy", "credit"])
    @allure.title("Отказ банка при вводе незарегистрированной карты ({payment_type})")
    def test_unknown_card(self, driver, db, payment_type):
        payment_page = open_form(driver, payment_type)
        payment_page.fill_form(DataHelper.get_unknown_card_data())
        payment_page.submit()

        payment_page.should_show_error_notification()
        assert db.get_orders_count() == 0

    @pytest.mark.parametrize("payment_type", ["buy", "credit"])
    @allure.title("Отправка пустой формы ({payment_type})")
    def test_submit_empty_form(self, driver, db, payment_type):
        payment_page = open_form(driver, payment_type)
        payment_page.fill_form(CardData("", "", "", "", ""))
        payment_page.submit()

        assert len(payment_page.get_validation_errors()) == 5
        assert db.get_orders_count() == 0

    @pytest.mark.parametrize("payment_type", ["buy", "credit"])
    @pytest.mark.parametrize("invalid_number", [
        "",
        "4444 4444 4444 444",
        "0000 0000 0000 0000",
        "abcd efgh ijkl mnop",
    ])
    @allure.title("Валидация поля «Номер карты»: '{invalid_number}' ({payment_type})")
    def test_invalid_card_number(self, driver, db, payment_type, invalid_number):
        card = DataHelper.get_approved_card_data()
        card.number = invalid_number

        payment_page = open_form(driver, payment_type)
        payment_page.fill_form(card)
        payment_page.submit()

        assert len(payment_page.get_validation_errors()) >= 1
        assert db.get_orders_count() == 0

    @pytest.mark.parametrize("payment_type", ["buy", "credit"])
    @pytest.mark.parametrize("invalid_month", ["", "00", "13", "5", "ab"])
    @allure.title("Валидация поля «Месяц»: '{invalid_month}' ({payment_type})")
    def test_invalid_month(self, driver, db, payment_type, invalid_month):
        card = DataHelper.get_approved_card_data()
        card.month = invalid_month

        payment_page = open_form(driver, payment_type)
        payment_page.fill_form(card)
        payment_page.submit()

        assert len(payment_page.get_validation_errors()) >= 1
        assert db.get_orders_count() == 0

    @pytest.mark.parametrize("payment_type", ["buy", "credit"])
    @allure.title("Валидация истёкшего месяца в текущем году ({payment_type})")
    def test_expired_month_current_year(self, driver, db, payment_type):
        if DataHelper.get_current_month() == "01":
            pytest.skip("В январе нет прошедшего месяца в рамках текущего года")

        card = DataHelper.get_approved_card_data()
        card.month = DataHelper.get_expired_month()
        card.year = DataHelper.get_current_year()

        payment_page = open_form(driver, payment_type)
        payment_page.fill_form(card)
        payment_page.submit()

        assert len(payment_page.get_validation_errors()) >= 1
        assert db.get_orders_count() == 0

    @pytest.mark.parametrize("payment_type", ["buy", "credit"])
    @pytest.mark.parametrize("invalid_year", [
        "",
        "00",
        "5",
        DataHelper.get_valid_year(-1),
        DataHelper.get_valid_year(6),
    ])
    @allure.title("Валидация поля «Год»: '{invalid_year}' ({payment_type})")
    def test_invalid_year(self, driver, db, payment_type, invalid_year):
        card = DataHelper.get_approved_card_data()
        card.year = invalid_year

        payment_page = open_form(driver, payment_type)
        payment_page.fill_form(card)
        payment_page.submit()

        assert len(payment_page.get_validation_errors()) >= 1
        assert db.get_orders_count() == 0

    @pytest.mark.parametrize("payment_type", ["buy", "credit"])
    @pytest.mark.parametrize("invalid_holder", [
        "",
        "Иван Иванов",
        "12345",
        "@#$%^&*",
        "A",
        "   ",
    ])
    @allure.title("Валидация поля «Владелец»: '{invalid_holder}' ({payment_type})")
    def test_invalid_holder(self, driver, db, payment_type, invalid_holder):
        card = DataHelper.get_approved_card_data()
        card.holder = invalid_holder

        payment_page = open_form(driver, payment_type)
        payment_page.fill_form(card)
        payment_page.submit()

        assert len(payment_page.get_validation_errors()) >= 1
        assert db.get_orders_count() == 0

    @pytest.mark.parametrize("payment_type", ["buy", "credit"])
    @pytest.mark.parametrize("invalid_cvc", ["1", "12", "000", "abc"])
    @allure.title("Валидация поля «CVC/CVV»: '{invalid_cvc}' ({payment_type})")
    def test_invalid_cvc(self, driver, db, payment_type, invalid_cvc):
        card = DataHelper.get_approved_card_data()
        card.cvc = invalid_cvc

        payment_page = open_form(driver, payment_type)
        payment_page.fill_form(card)
        payment_page.submit()

        assert len(payment_page.get_validation_errors()) >= 1
        assert db.get_orders_count() == 0

    @pytest.mark.parametrize("payment_type", ["buy", "credit"])
    @allure.title("Пустой CVC: ошибка только под CVC, поле «Владелец» без ошибки ({payment_type})")
    def test_empty_cvc_holder_valid(self, driver, db, payment_type):
        card = DataHelper.get_approved_card_data()
        card.cvc = ""

        payment_page = open_form(driver, payment_type)
        payment_page.fill_form(card)
        payment_page.submit()

        assert payment_page.get_field_error("CVC/CVV") is not None, "Ожидалась ошибка под полем CVC/CVV"
        assert payment_page.get_field_error("Владелец") is None, "Поле «Владелец» не должно подсвечиваться ошибкой"
        assert db.get_orders_count() == 0
