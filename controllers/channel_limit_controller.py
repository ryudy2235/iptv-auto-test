"""
시청 채널 제한 컨트롤러
- 설정 메뉴 진입 (키코드)
- Appium으로 UI 요소 값 읽기
"""
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from drivers.remote_control import RemoteControl
from utils.logger import setup_logger

logger = setup_logger("channel_limit_controller")

PACKAGE = "com.kt.androidtv"
SUBMENU_XPATH = '(//android.widget.LinearLayout[@resource-id="com.kt.androidtv:id/subMenuItem"])[4]'


class ChannelLimitController:

    def __init__(self, appium_driver, remote: RemoteControl):
        self.driver = appium_driver
        self.remote = remote
        self.wait = WebDriverWait(self.driver, timeout=10)

    def enter_settings(self):
        """BOOKMARK(174) → OK(23) 으로 설정 화면 진입"""
        self.remote.press("BOOKMARK", wait_after=1.0)
        self.remote.press("OK", wait_after=1.5)
        logger.info("설정 화면 진입")

    def get_restriction_count(self) -> str:
        """
        시청채널 제한 항목의 현재 개수 반환.
        예: "0개", "2개"
        """
        container = self.wait.until(
            EC.presence_of_element_located((AppiumBy.XPATH, SUBMENU_XPATH))
        )
        count = container.find_element(AppiumBy.ID, f"{PACKAGE}:id/detailInfo1")
        text = count.text
        logger.info(f"시청채널 제한 개수: {text}")
        return text
