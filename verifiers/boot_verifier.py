"""
부팅 검증기
- 기존 Boot_checker.py 로직 통합
- 앱 PID 체크, 채널 이벤트 감지, 리로딩 판정
"""
import time
from dataclasses import dataclass, field
from typing import Dict, Optional
from drivers.adb_session import ADBSession
from utils.logger import setup_logger

logger = setup_logger("boot_verifier")


@dataclass
class BootCheckResult:
    """부팅 검증 결과"""
    passed: bool                                # 전체 PASS/FAIL
    app_results: Dict[str, dict] = field(default_factory=dict)
    # 예: {"Sode": {"pid": "1234", "started": True, "reloaded": False}}
    reloaded_apps: list = field(default_factory=list)
    channel_event_received: bool = False
    details: str = ""


class BootVerifier:
    """
    STB 부팅 완료 검증.
    
    검증 흐름:
    1. 각 앱의 PID가 뜨는지 확인 (부팅 진행 중)
    2. 채널 이벤트(onChannelEventData) 수신 확인
    3. 일정 시간 후 PID 재확인 → 리로딩 발생 여부 판정
    """

    def __init__(self, session: ADBSession, config: dict):
        self.session = session
        self.apps = config.get("boot_check_apps", [])
        self.timeouts = config.get("timeouts", {})

    def get_pid(self, package_name: str, timeout: int = None) -> Optional[str]:
        """
        특정 앱의 PID를 폴링으로 확인.
        기존 get_pid_sode, get_pid_systemapp 등 6개 함수를 하나로 통합.
        
        Returns:
            PID 문자열 또는 None(타임아웃)
        """
        if timeout is None:
            timeout = self.timeouts.get("app_pid_check", 60)
        poll_interval = self.timeouts.get("app_pid_poll_interval", 5)

        start_time = time.time()
        cmd = f"pidof {package_name}"

        while time.time() - start_time < timeout:
            result = self.session.run(cmd)
            if result.strip():
                logger.info(f"{package_name} PID: {result.strip()}")
                return result.strip()
            time.sleep(poll_interval)

        logger.warning(f"{package_name} PID 확인 실패 (타임아웃 {timeout}초)")
        return None

    def wait_for_channel_event(self, timeout: int = None) -> bool:
        """
        채널 이벤트(onChannelEventData) 수신 대기.
        기존 setchannel_start 함수 통합.
        """
        if timeout is None:
            timeout = self.timeouts.get("channel_event_wait", 60)
        poll_interval = self.timeouts.get("app_pid_poll_interval", 5)

        start_time = time.time()
        cmd = "logcat -d | grep -i onChannelEventData"

        while time.time() - start_time < timeout:
            result = self.session.run(cmd)
            if "onChannelEventData" in result:
                logger.info("채널 이벤트 수신 확인")
                return True
            time.sleep(poll_interval)

        logger.warning(f"채널 이벤트 미수신 (타임아웃 {timeout}초)")
        return False

    def verify_boot(self) -> BootCheckResult:
        """
        부팅 완료 종합 검증.
        
        전체 흐름 (기존 Main_test.py Step 5 로직):
        1. 모든 앱 PID 확인 (first PID)
        2. 채널 이벤트 대기
        3. 안정화 대기
        4. PID 재확인 (last PID) → 리로딩 판정
        """
        result = BootCheckResult(passed=True)

        # --- 1단계: 각 앱 PID 확인 ---
        first_pids = {}
        for app in self.apps:
            name = app["name"]
            package = app["package"]
            pid = self.get_pid(package)

            if pid is None:
                result.app_results[name] = {
                    "pid": None, "started": False, "reloaded": False
                }
                result.passed = False
                result.details += f"{name} 앱 실행 실패. "
                logger.error(f"{name}({package}) 앱 실행 실패")
                return result  # 하나라도 실패하면 즉시 종료
            else:
                first_pids[name] = pid
                result.app_results[name] = {
                    "pid": pid, "started": True, "reloaded": False
                }
                logger.info(f"{name} 앱 실행 확인 (PID: {pid})")

        # --- 2단계: 채널 이벤트 대기 ---
        result.channel_event_received = self.wait_for_channel_event()

        # --- 3단계: 안정화 대기 ---
        stable_wait = self.timeouts.get("boot_stable_wait", 30)
        logger.info(f"부팅 안정화 대기 {stable_wait}초...")
        time.sleep(stable_wait)

        # --- 4단계: PID 재확인 (리로딩 판정) ---
        for app in self.apps:
            name = app["name"]
            package = app["package"]
            last_pid = self.get_pid(package, timeout=10)

            if last_pid and first_pids.get(name) != last_pid:
                result.app_results[name]["reloaded"] = True
                result.reloaded_apps.append(name)
                logger.warning(f"{name} 앱 리로딩 발생 (PID: {first_pids[name]} → {last_pid})")

        if result.reloaded_apps:
            result.passed = False
            result.details += f"리로딩 발생 앱: {', '.join(result.reloaded_apps)}"
        else:
            result.details = "모든 앱 정상 부팅 완료 (리로딩 없음)"

        logger.info(f"부팅 검증 결과: {'PASS' if result.passed else 'FAIL'} - {result.details}")
        return result
