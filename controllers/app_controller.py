"""
앱 관리 컨트롤러
- 앱 실행, 종료, 상태 확인
- 향후 SK스토아 등 앱 테스트에서 사용
"""
from drivers.adb_driver import ADBDriver
from drivers.adb_session import ADBSession
from utils.logger import setup_logger

logger = setup_logger("app_controller")


class AppController:
    """STB 앱 제어"""

    def __init__(self, adb: ADBDriver, session: ADBSession = None):
        self.adb = adb
        self.session = session

    def launch_app(self, package_name: str, activity_name: str = None):
        """앱 실행"""
        if activity_name:
            cmd = f"shell am start -n {package_name}/{activity_name}"
        else:
            cmd = f"shell monkey -p {package_name} -c android.intent.category.LAUNCHER 1"
        self.adb.execute(cmd)
        logger.info(f"앱 실행: {package_name}")

    def force_stop(self, package_name: str):
        """앱 강제 종료"""
        self.adb.execute(f"shell am force-stop {package_name}")
        logger.info(f"앱 종료: {package_name}")

    def is_running(self, package_name: str) -> bool:
        """앱 실행 중 여부"""
        if self.session:
            result = self.session.run(f"pidof {package_name}")
        else:
            result = self.adb.execute(f"shell pidof {package_name}").stdout.strip()
        return bool(result)

    def get_current_activity(self) -> str:
        """현재 포그라운드 Activity"""
        result = self.adb.execute(
            "shell dumpsys activity activities | grep mResumedActivity"
        )
        return result.stdout.strip()
