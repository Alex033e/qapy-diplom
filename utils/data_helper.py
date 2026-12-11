from dataclasses import dataclass
from datetime import datetime
import random
from faker import Faker

fake = Faker("en_US")


@dataclass
class CardData:
    number: str
    month: str
    year: str
    holder: str
    cvc: str


class DataHelper:
    APPROVED_CARD = "4444 4444 4444 4441"
    DECLINED_CARD = "4444 4444 4444 4442"
    UNKNOWN_CARD = "4444 4444 4444 4443"

    @staticmethod
    def get_current_month() -> str:
        return f"{datetime.now().month:02d}"

    @staticmethod
    def get_current_year() -> str:
        return f"{datetime.now().year % 100:02d}"

    @staticmethod
    def get_valid_month(shift_months: int = 1) -> str:
        now = datetime.now()
        month = (now.month + shift_months - 1) % 12 + 1
        return f"{month:02d}"

    @staticmethod
    def get_valid_year(shift_years: int = 1) -> str:
        year = (datetime.now().year + shift_years) % 100
        return f"{year:02d}"

    @staticmethod
    def get_expired_month() -> str:
        now = datetime.now()
        if now.month == 1:
            return "12"
        return f"{now.month - 1:02d}"

    @staticmethod
    def get_valid_holder() -> str:
        return f"{fake.first_name()} {fake.last_name()}".upper()

    @staticmethod
    def get_valid_cvc() -> str:
        return f"{random.randint(100, 999)}"

    @classmethod
    def get_approved_card_data(cls) -> CardData:
        return CardData(
            number=cls.APPROVED_CARD,
            month=cls.get_valid_month(),
            year=cls.get_valid_year(),
            holder=cls.get_valid_holder(),
            cvc=cls.get_valid_cvc(),
        )

    @classmethod
    def get_declined_card_data(cls) -> CardData:
        return CardData(
            number=cls.DECLINED_CARD,
            month=cls.get_valid_month(),
            year=cls.get_valid_year(),
            holder=cls.get_valid_holder(),
            cvc=cls.get_valid_cvc(),
        )

    @classmethod
    def get_unknown_card_data(cls) -> CardData:
        return CardData(
            number=cls.UNKNOWN_CARD,
            month=cls.get_valid_month(),
            year=cls.get_valid_year(),
            holder=cls.get_valid_holder(),
            cvc=cls.get_valid_cvc(),
        )
