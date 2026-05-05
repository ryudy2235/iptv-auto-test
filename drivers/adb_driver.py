"""
ADB 드라이버
- subprocess로 직접 adb 명령 실행 (세션 밖에서)
- 연결, 루트, 리부팅 등 세션 없이 실행해야 하는 명령용
"""
import subprocess
from utils.logger import setup_logger

logger = setup_logger("adb_driver")


class ADBDriver:
    """
    ADB 명령 래퍼.
    세션(ADBSession) 밖에서 실행해야 하는 명령들을 담당합니다.
    (root, reboot, wait-for-device 등)
    """

    def __init__(self, device_id: str):
        self.device_id = device_id

    def execute(self, command: str, timeout: int = 30) -> subprocess.CompletedProcess:
        """adb -s {device_id} {command} 실행"""
        cmd = f"adb -s {self.device_id} {command}"
        logger.debug(f"실행: {cmd}")
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, timeout=timeout
        )
        return result

    def get_root(self) -> str:
        """
        루트 권한 획득 후 현재 사용자 반환.
        
        Returns:
            "root" 또는 "shell"
        """
        # 기존 Root_manager.py 로직
        self.execute("root")
        result = self.execute("shell whoami")
        user_type = result.stdout.strip()
        logger.info(f"[{self.device_id}] 현재 권한: {user_type}")
        return user_type

    def reboot(self) -> bool:
        """
        장비 리부팅 명령 전송.
        
        Returns:
            True: 명령 성공 / False: 명령 실패
        """
        # 기존 Reboot_manager.py 로직
        logger.info(f"[{self.device_id}] 리부팅 명령 전송")
        result = self.execute("reboot")
        success = result.returncode == 0
        return success

    def wait_for_device(self, timeout: int = 120) -> bool:
        """
        장비 재연결 대기.
        
        Returns:
            True: 연결 성공 / False: 타임아웃
        """
        # 기존 Reboot_check.py 로직
        logger.info(f"[{self.device_id}] 장치 연결 대기 중... (최대 {timeout}초)")
        try:
            subprocess.run(
                f"adb -s {self.device_id} wait-for-device",
                shell=True, timeout=timeout
            )
            logger.info(f"[{self.device_id}] 장치 연결 확인")
            return True
        except subprocess.TimeoutExpired:
            logger.error(f"[{self.device_id}] 장치 연결 타임아웃 ({timeout}초)")
            return False

    def is_connected(self) -> bool:
        """ADB 연결 상태 확인"""
        result = self.execute("get-state")
        return result.stdout.strip() == "device"
