"""
채널 이동 검증기
- 캡처보드 프레임을 분석해서 채널 전환 성공 여부 판정
- 블랙스크린 지속 시간 기준으로 PASS/FAIL 결정
"""
import time
import cv2
from dataclasses import dataclass
from drivers.capture_driver import CaptureDriver
from verifiers.image_verifier import ImageVerifier
from utils.logger import setup_logger

logger = setup_logger("channel_verifier")


@dataclass
class ChannelChangeResult:
    """채널 이동 검증 결과"""
    passed: bool
    black_screen_detected: bool       # 블랙스크린이 감지됐는지
    black_screen_duration: float      # 블랙스크린 지속 시간 (초)
    fail_frame_path: str = ""         # FAIL 시 저장된 스크린샷 경로
    details: str = ""


class ChannelVerifier:
    """
    채널 이동 후 캡처보드 화면을 모니터링해서 전환 성공 여부를 판정.

    판정 기준:
    - 블랙스크린이 fail_threshold 초 미만으로 유지되다 정상 영상으로 복귀 → PASS
    - 블랙스크린이 fail_threshold 초 이상 지속 → FAIL
    - transition_timeout 내에 블랙스크린 미감지 → FAIL (키 입력 미반응 의심)
    """

    def __init__(self, capture: CaptureDriver, verifier: ImageVerifier, config: dict):
        self.capture = capture
        self.verifier = verifier
        cfg = config.get("channel_change", {})
        self.fail_threshold = cfg.get("black_screen_fail_threshold", 5)
        self.capture_interval = cfg.get("capture_interval", 0.5)
        self.transition_timeout = cfg.get("transition_timeout", 15)

    def verify(self, fail_screenshot_path: str = "fail_black.png") -> ChannelChangeResult:
        """
        채널 전환 후 호출. transition_timeout 동안 프레임을 모니터링.

        Args:
            fail_screenshot_path: FAIL 시 블랙스크린 저장 경로
        """
        logger.info("채널 전환 모니터링 시작")

        black_start = None
        black_detected = False
        deadline = time.time() + self.transition_timeout

        while time.time() < deadline:
            frame = self.capture.capture_frame()
            if frame is None:
                time.sleep(self.capture_interval)
                continue

            if self.verifier.is_black_screen(frame):
                if black_start is None:
                    black_start = time.time()
                    black_detected = True
                    logger.info("블랙스크린 감지 - 채널 전환 중")

                duration = time.time() - black_start
                if duration >= self.fail_threshold:
                    cv2.imwrite(fail_screenshot_path, frame)
                    logger.warning(f"블랙스크린 {duration:.1f}초 지속 → FAIL (저장: {fail_screenshot_path})")
                    return ChannelChangeResult(
                        passed=False,
                        black_screen_detected=True,
                        black_screen_duration=round(duration, 2),
                        fail_frame_path=fail_screenshot_path,
                        details=f"블랙스크린 {duration:.1f}초 지속"
                    )
            else:
                if black_start is not None:
                    duration = time.time() - black_start
                    logger.info(f"정상 영상 복귀 (블랙 지속: {duration:.1f}초) → PASS")
                    return ChannelChangeResult(
                        passed=True,
                        black_screen_detected=True,
                        black_screen_duration=round(duration, 2),
                        details=f"채널 전환 완료 (블랙 {duration:.1f}초)"
                    )

            time.sleep(self.capture_interval)

        # transition_timeout 내 블랙스크린 미감지
        logger.warning("블랙스크린 미감지 → 키 입력 미반응 의심")
        return ChannelChangeResult(
            passed=False,
            black_screen_detected=False,
            black_screen_duration=0.0,
            details="블랙스크린 미감지 - 채널 전환 여부 불명확"
        )
