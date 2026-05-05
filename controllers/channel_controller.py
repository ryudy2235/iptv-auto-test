"""
채널 이동 컨트롤러
- 채널 번호 입력, CH UP/DOWN 등
- 향후 채널 이동 자동화 테스트에서 사용
"""
import time
from drivers.remote_control import RemoteControl
from drivers.adb_driver import ADBDriver
from utils.logger import setup_logger

logger = setup_logger("channel_controller")


class ChannelController:
    """채널 이동 관련 액션"""

    def __init__(self, remote: RemoteControl, adb: ADBDriver):
        self.remote = remote
        self.adb = adb

    def go_to_channel(self, channel_number: str, wait_after: float = 5.0):
        """특정 채널 번호로 직접 이동"""
        logger.info(f"채널 이동: {channel_number}")
        self.remote.press_number(channel_number)
        time.sleep(wait_after)

    def channel_up(self, count: int = 1, interval: float = 2.0):
        """채널 업 N회"""
        for i in range(count):
            self.remote.press("CH_UP", wait_after=interval)
            logger.debug(f"채널 업 {i+1}/{count}")

    def channel_down(self, count: int = 1, interval: float = 2.0):
        """채널 다운 N회"""
        for i in range(count):
            self.remote.press("CH_DOWN", wait_after=interval)
            logger.debug(f"채널 다운 {i+1}/{count}")
