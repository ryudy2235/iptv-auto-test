"""
리모컨 드라이버
- ADB keyevent로 리모컨 키 입력 시뮬레이션
- 채널 이동, 메뉴 탐색 등에 사용
"""
import time
from drivers.adb_driver import ADBDriver
from utils.logger import setup_logger

logger = setup_logger("remote_control")


class RemoteControl:
    """
    ADB keyevent 기반 리모컨 입력.
    채널 이동 자동화 등에서 사용합니다.
    """

    # Android KeyEvent 코드 매핑
    KEYS = {
        "UP": 19, "DOWN": 20, "LEFT": 21, "RIGHT": 22,
        "OK": 23, "ENTER": 66,
        "BACK": 4, "HOME": 3,
        "CH_UP": 166, "CH_DOWN": 167,
        "MENU": 82, "GUIDE": 172, "BOOKMARK": 174,
        "RED": 183, "GREEN": 184, "YELLOW": 185, "BLUE": 186,
        "POWER": 26,
        "0": 7, "1": 8, "2": 9, "3": 10, "4": 11,
        "5": 12, "6": 13, "7": 14, "8": 15, "9": 16,
    }

    def __init__(self, adb: ADBDriver):
        self.adb = adb

    def press(self, key: str, wait_after: float = 0.5):
        """단일 키 입력"""
        keycode = self.KEYS.get(key.upper())
        if keycode is None:
            raise ValueError(f"알 수 없는 키: {key}")
        self.adb.execute(f"shell input keyevent {keycode}")
        logger.debug(f"키 입력: {key} (keycode={keycode})")
        time.sleep(wait_after)

    def press_number(self, number: str, interval: float = 0.3):
        """채널 번호 입력 (예: '15' → 1, 5 순차 입력)"""
        for digit in str(number):
            self.press(digit, wait_after=interval)
        logger.info(f"채널 번호 입력: {number}")

    def press_sequence(self, keys: list, interval: float = 0.3):
        """키 시퀀스 입력"""
        for key in keys:
            self.press(key, wait_after=interval)
