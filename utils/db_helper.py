from sqlalchemy import create_engine, text


class DBHelper:
    def __init__(self, db_type: str = "mysql"):
        if db_type == "mysql":
            url = "mysql+pymysql://app:pass@localhost:3306/app"
        elif db_type == "postgres":
            url = "postgresql+psycopg2://app:pass@localhost:5432/app"
        else:
            raise ValueError(f"Неподдерживаемый тип БД: {db_type}")

        self.engine = create_engine(url)

    def clear_tables(self):
        with self.engine.begin() as conn:
            conn.execute(text("DELETE FROM order_entity;"))
            conn.execute(text("DELETE FROM payment_entity;"))
            conn.execute(text("DELETE FROM credit_request_entity;"))

    def get_payment_status(self) -> str | None:
        with self.engine.connect() as conn:
            result = conn.execute(
                text("SELECT status FROM payment_entity ORDER BY created DESC LIMIT 1;")
            ).scalar()
            return result

    def get_credit_status(self) -> str | None:
        with self.engine.connect() as conn:
            result = conn.execute(
                text("SELECT status FROM credit_request_entity ORDER BY created DESC LIMIT 1;")
            ).scalar()
            return result

    def get_orders_count(self) -> int:
        with self.engine.connect() as conn:
            result = conn.execute(text("SELECT COUNT(*) FROM order_entity;")).scalar()
            return int(result or 0)

    def get_last_order(self) -> dict | None:
        with self.engine.connect() as conn:
            row = conn.execute(
                text("SELECT * FROM order_entity ORDER BY created DESC LIMIT 1;")
            ).mappings().first()
            return dict(row) if row else None
