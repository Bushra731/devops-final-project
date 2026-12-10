import time
import unittest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

APP_URL = "http://localhost:30080"
SELENIUM_URL = "http://localhost:4444"


class TaskAppTest(unittest.TestCase):

    def setUp(self):
        options = webdriver.ChromeOptions()
        options.add_argument("--headless=new")
        self.driver = webdriver.Remote(command_executor=SELENIUM_URL, options=options)
        self.wait = WebDriverWait(self.driver, 15)

    def tearDown(self):
        self.driver.quit()

    def add_task(self, name):
        self.driver.get(APP_URL)
        self.driver.find_element(By.ID, "task-input").send_keys(name)
        self.driver.find_element(By.ID, "add-btn").click()
        self.wait.until(EC.text_to_be_present_in_element((By.ID, "task-list"), name))

    def test_1_page_loads(self):
        self.driver.get(APP_URL)
        self.assertEqual(self.driver.title, "Task Manager")
        heading = self.driver.find_element(By.TAG_NAME, "h1").text
        self.assertEqual(heading, "Task Manager")

    def test_2_add_task(self):
        name = f"Selenium task {int(time.time())}"
        self.add_task(name)

    def test_3_delete_task(self):
        name = f"Delete me {int(time.time())}"
        self.add_task(name)
        delete_btn = self.driver.find_element(
            By.XPATH, f"//li[span[text()='{name}']]/button"
        )
        delete_btn.click()
        self.wait.until_not(EC.text_to_be_present_in_element((By.ID, "task-list"), name))


if __name__ == "__main__":
    unittest.main(verbosity=2)
