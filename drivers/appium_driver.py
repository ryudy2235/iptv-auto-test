"""
Appium 드라이버
- Appium WebDriver 세션 생성/관리
- uiautomator2 기반 STB UI 요소 탐색용
"""
from appium import webdriver
from appium.options.android import UiAutomator2Options
from utils.logger import setup_logger

logger = setup_logger("appium_driver")


class AppiumDriver:

    def __init__(self, config: dict):
        options = UiAutomator2Options()
        options.platform_name = "Android"
        options.udid = config["stb"]["device_id"]
        options.app_package = "com.kt.androidtv"
        options.no_reset = True
        options.dont_stop_app_on_reset = True
        options.new_command_timeout = 120

        url = config["appium"]["url"]
        logger.info(f"Appium 연결: {url}")
        self.driver = webdriver.Remote(url, options=options)
        logger.info("Appium 세션 시작")

    def get(self):
        return self.driver

    def quit(self):
        self.driver.quit()
        logger.info("Appium 세션 종료")
