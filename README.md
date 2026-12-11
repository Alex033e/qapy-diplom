# Автоматизация тестирования веб-сервиса покупки тура «Путешествие дня»

Репозиторий содержит фреймворк автоматизированного UI- и DB-тестирования комплексного веб-сервиса покупки тура (`aqa-shop.jar`), взаимодействующего с эмулятором банковских шлюзов (`gate-simulator`) и двумя реляционными СУБД: **MySQL 8.0** и **PostgreSQL 15**.

## Архитектура и стек технологий
* **Язык программирования:** Python 3.11+
* **Тестовый фреймворк:** Pytest
* **UI-автоматизация:** Selenium WebDriver (Chrome)
* **Работа с СУБД:** SQLAlchemy, PyMySQL, psycopg2-binary
* **Генерация тестовых данных:** Faker
* **Отчётность:** Allure (`allure-pytest`)
* **Инфраструктура:** Docker, Docker Compose, Java (JDK 11+), Node.js 18+

## Структура проекта
```text
qapy-diplom/
├── gate-simulator/         # Эмулятор банковских шлюзов (Payment Gate / Credit Gate)
├── pages/                  # Page Object модели страниц веб-приложения
│   ├── main_page.py        # Главная страница и навигация между формами оплаты
│   └── payment_page.py     # Форма ввода данных карты, валидация и уведомления
├── tests/                  # Набор автоматизированных тестов
│   └── test_tour_purchase.py
├── utils/                  # Вспомогательные модули
│   ├── data_helper.py      # Генерация валидных/невалидных карт и данных держателя
│   └── db_helper.py        # Очистка и SQL-проверки таблиц в MySQL и PostgreSQL
├── aqa-shop.jar            # Тестируемое приложение (SUT)
├── application.properties  # Конфигурация подключения SUT к БД и шлюзам
├── conftest.py             # Фикстуры Pytest (браузер, БД, скриншоты Allure)
├── docker-compose.yml      # Конфигурация контейнеров MySQL, PostgreSQL и gate-simulator
├── pytest.ini              # Параметры запуска Pytest
├── requirements.txt        # Зависимости Python
├── Plan.md                 # План автоматизации тестирования
├── Report.md               # Отчёт по итогам тестирования
└── Summary.md              # Отчёт по итогам автоматизации
```

## Проектная документация
* [План автоматизации тестирования (`Plan.md`)](Plan.md)
* [Отчёт по итогам тестирования (`Report.md`)](Report.md)
* [Отчёт по итогам автоматизации (`Summary.md`)](Summary.md)

---

## Инструкция по развёртыванию и запуску тестов

### 1. Предварительные требования
Для локального запуска требуются:
* **Python** 3.11 или выше
* **Java (JDK)** 11 или выше
* **Docker** и **Docker Compose**
* **Google Chrome** актуальной версии
* **Allure CLI** (для генерации и просмотра графических отчётов)

### 2. Клонирование репозитория и настройка окружения
```bash
git clone https://github.com/Alex033e/qapy-diplom.git
cd qapy-diplom
python -m venv .venv
```

Активируйте виртуальное окружение:
* **Windows (Git Bash):** `source .venv/Scripts/activate`
* **Windows (PowerShell / CMD):** `.venv\Scripts\activate`
* **Linux / macOS:** `source .venv/bin/activate`

Установите зависимости:
```bash
pip install -r requirements.txt
```

### 3. Запуск инфраструктуры (БД и симулятор банка)
Поднимите контейнеры с MySQL, PostgreSQL и `gate-simulator`:
```bash
docker-compose up -d
```
Убедитесь, что все три сервиса перешли в состояние `Up`:
```bash
docker-compose ps
```

### 4. Запуск тестируемого приложения и прогон автотестов

#### Вариант А: Прогон на MySQL 8.0
1. Запустите `aqa-shop.jar` с подключением к MySQL:
   ```bash
   java -jar aqa-shop.jar --spring.datasource.url=jdbc:mysql://localhost:3306/app
   ```
2. В отдельном окне терминала (с активированным `.venv`) запустите тесты:
   ```bash
   pytest --db=mysql
   ```

#### Вариант Б: Прогон на PostgreSQL 15
1. Остановите предыдущий экземпляр SUT (`Ctrl + C`) и запустите `aqa-shop.jar` с подключением к PostgreSQL:
   ```bash
   java -jar aqa-shop.jar --spring.datasource.url=jdbc:postgresql://localhost:5432/app
   ```
2. В отдельном окне терминала (с активированным `.venv`) запустите тесты:
   ```bash
   pytest --db=postgres
   ```

### 5. Формирование отчёта Allure
Для просмотра результатов прогона в браузере выполните:
```bash
allure serve allure-results
```

### 6. Остановка стенда
После завершения работы остановите контейнеры:
```bash
docker-compose down
```
