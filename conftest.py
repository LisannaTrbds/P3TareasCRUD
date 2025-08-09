import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import os
from datetime import datetime

@pytest.fixture
def browser():
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    yield driver
    driver.quit()

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item):
    outcome = yield
    rep = outcome.get_result()
    if rep.when == "call":  
        try:
            browser = item.funcargs['browser']
            os.makedirs("screenshots", exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
           
            resultado = "PASSED" if rep.passed else "FAILED"
            filename = f"screenshots/screenshot_{item.name}_{resultado}_{timestamp}.png"
            browser.save_screenshot(filename)
            print(f" Captura guardada: {filename}")
        except Exception as e:
            print(f"No se pudo guardar la captura: {e}")