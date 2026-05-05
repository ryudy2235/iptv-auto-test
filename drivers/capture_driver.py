"""
캡처보드 드라이버
- OpenCV를 통한 HDMI 캡처보드 영상 취득
- 채널 이동 검증 등에 사용
"""
import cv2
from utils.logger import setup_logger

logger = setup_logger("capture_driver")


class CaptureDriver:
    """캡처보드를 통한 실제 TV 화면 취득."""

    def __init__(self, device_index: int = 0):
        self.device_index = device_index
        self.cap = cv2.VideoCapture(device_index)
        if not self.cap.isOpened():
            raise RuntimeError(
                f"캡처보드(index={device_index}) 연결 실패. "
                "다른 프로그램(PotPlayer 등)이 장치를 점유 중인지 확인하세요."
            )
        logger.info(f"CaptureDriver 초기화 완료 (device={device_index})")

    def capture_frame(self):
        """현재 프레임 1장 캡처. 실패 시 None 반환."""
        ret, frame = self.cap.read()
        if not ret:
            logger.warning("프레임 캡처 실패")
            return None
        return frame

    def capture_and_save(self, save_path: str) -> bool:
        """캡처 후 파일 저장. 성공 시 True 반환."""
        frame = self.capture_frame()
        if frame is None:
            return False
        cv2.imwrite(save_path, frame)
        logger.info(f"프레임 저장: {save_path}")
        return True

    def release(self):
        """캡처보드 장치 해제."""
        if self.cap:
            self.cap.release()
            logger.info("CaptureDriver 해제")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.release()
