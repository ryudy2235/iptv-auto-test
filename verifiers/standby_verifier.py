"""
대기/동작 모드 전환 검증기
- ADB로 모드 전환 확인
- 캡처보드로 동작모드 복귀 후 AV 출력 확인
"""
import time
from dataclasses import dataclass
from drivers.adb_session import ADBSession
from drivers.capture_driver import CaptureDriver
from verifiers.image_verifier import ImageVerifier
from utils.logger import setup_logger

logger = setup_logger("standby_verifier")


@dataclass
class StandbyResult:
    """대기/동작 모드 전환 검증 결과"""
    passed: bool
    standby_confirmed: bool       # 대기모드 진입 확인 여부
    wakeup_confirmed: bool        # 동작모드 복귀 확인 여부
    av_output_ok: bool            # AV 영상 출력 정상 여부
    fail_frame_path: str = ""     # FAIL 시 저장된 스크린샷 경로
    details: str = ""


class StandbyVerifier:
    """
    대기/동작 모드 전환 검증.

    검증 흐름:
    1. POWER 키 입력 후 ADB로 Asleep 확인 → 대기모드 진입
    2. POWER 키 입력 후 ADB로 Awake 확인 → 동작모드 복귀
    3. wakeup_stable_wait 대기 후 캡처보드로 AV 출력 확인
    """

    def __init__(self, session: ADBSession, capture: CaptureDriver,
                 img_verifier: ImageVerifier, config: dict):
        self.session = session
        self.capture = capture
        self.img_verifier = img_verifier
        cfg = config.get("standby_mode", {})
        self.standby_timeout = cfg.get("standby_confirm_timeout", 15)
        self.awake_timeout = cfg.get("awake_confirm_timeout", 30)
        self.wakeup_stable_wait = cfg.get("wakeup_stable_wait", 25)
        self.poll_interval = cfg.get("poll_interval", 2)

    def _get_wakefulness(self) -> str:
        """현재 전원 상태 반환 (Awake / Asleep)"""
        result = self.session.run("dumpsys power | grep mWakefulness")
        if "Asleep" in result:
            return "Asleep"
        if "Awake" in result:
            return "Awake"
        return "Unknown"

    def _wait_for_state(self, target: str, timeout: int) -> bool:
        """target 상태가 될 때까지 폴링. 성공 시 True 반환."""
        deadline = time.time() + timeout
        while time.time() < deadline:
            state = self._get_wakefulness()
            logger.debug(f"현재 상태: {state}")
            if state == target:
                logger.info(f"{target} 상태 확인")
                return True
            time.sleep(self.poll_interval)
        logger.warning(f"{target} 상태 전환 실패 (타임아웃 {timeout}초)")
        return False

    def verify_standby(self, cycle: int = 1,
                       fail_screenshot_path: str = "reports/fail_standby.png") -> StandbyResult:
        """
        대기모드 진입 확인.

        Args:
            cycle: 현재 반복 회차 (로그용)
            fail_screenshot_path: FAIL 시 스크린샷 저장 경로
        """
        logger.info(f"[{cycle}회차] 대기모드 진입 확인 시작")
        confirmed = self._wait_for_state("Asleep", self.standby_timeout)

        if not confirmed:
            return StandbyResult(
                passed=False,
                standby_confirmed=False,
                wakeup_confirmed=False,
                av_output_ok=False,
                details="대기모드 진입 실패 - POWER 키 미반응 의심"
            )

        return StandbyResult(
            passed=True,
            standby_confirmed=True,
            wakeup_confirmed=False,
            av_output_ok=False,
            details="대기모드 진입 확인"
        )

    def verify_wakeup(self, cycle: int = 1,
                      fail_screenshot_path: str = "reports/fail_wakeup.png") -> StandbyResult:
        """
        동작모드 복귀 확인 + AV 출력 확인.

        Args:
            cycle: 현재 반복 회차 (로그용)
            fail_screenshot_path: FAIL 시 스크린샷 저장 경로
        """
        logger.info(f"[{cycle}회차] 동작모드 복귀 확인 시작")
        confirmed = self._wait_for_state("Awake", self.awake_timeout)

        if not confirmed:
            return StandbyResult(
                passed=False,
                standby_confirmed=True,
                wakeup_confirmed=False,
                av_output_ok=False,
                details="동작모드 복귀 실패 - POWER 키 미반응 의심"
            )

        logger.info(f"홈화면 → AV 출력 대기 {self.wakeup_stable_wait}초...")
        time.sleep(self.wakeup_stable_wait)

        frame = self.capture.capture_frame()
        if frame is None:
            return StandbyResult(
                passed=False,
                standby_confirmed=True,
                wakeup_confirmed=True,
                av_output_ok=False,
                details="캡처보드 프레임 취득 실패"
            )

        if self.img_verifier.is_black_screen(frame):
            import cv2
            cv2.imwrite(fail_screenshot_path, frame)
            logger.warning(f"AV 출력 이상 - 블랙스크린 감지 (저장: {fail_screenshot_path})")
            return StandbyResult(
                passed=False,
                standby_confirmed=True,
                wakeup_confirmed=True,
                av_output_ok=False,
                fail_frame_path=fail_screenshot_path,
                details="동작모드 복귀 후 AV 출력 이상 (블랙스크린)"
            )

        logger.info(f"[{cycle}회차] AV 출력 정상 확인 → PASS")
        return StandbyResult(
            passed=True,
            standby_confirmed=True,
            wakeup_confirmed=True,
            av_output_ok=True,
            details="동작모드 복귀 및 AV 출력 정상"
        )
