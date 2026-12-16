import allure
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from utils.db_helper import DBHelper


def pytest_addoption(parser):
    parser.addoption(
        "--db",
        action="store",
        default="mysql",
        choices=["mysql", "postgres"],
        help="Выбор СУБД для тестов: mysql или postgres",
    )


@pytest.fixture(scope="session")
def db(request) -> DBHelper:
    db_type = request.config.getoption("--db")
    return DBHelper(db_type=db_type)


@pytest.fixture(autouse=True)
def clean_db(db: DBHelper):
    db.clear_tables()
    yield


@pytest.fixture
def driver(request):
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1920,1080")
    browser = webdriver.Chrome(options=options)
    yield browser

    if hasattr(request.node, "rep_call") and request.node.rep_call.failed:
        allure.attach(
            browser.get_screenshot_as_png(),
            name="screenshot_on_failure",
            attachment_type=allure.attachment_type.PNG,
        )
    browser.quit()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)
