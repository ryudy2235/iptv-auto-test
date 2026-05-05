"""
이미지 검증기
- 블랙스크린 감지
- 캡처보드 프레임 분석에 사용
"""
import cv2
import numpy as np
from utils.logger import setup_logger

logger = setup_logger("image_verifier")


class ImageVerifier:
    """캡처보드 프레임 분석 기반 검증."""

    def __init__(self, black_screen_threshold: int = 10):
        self.black_screen_threshold = black_screen_threshold

    def is_black_screen(self, frame) -> bool:
        """
        프레임의 평균 밝기가 threshold 미만이면 블랙스크린으로 판정.

        Returns:
            True: 블랙스크린 / False: 정상 영상
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        brightness = np.mean(gray)
        is_black = brightness < self.black_screen_threshold
        logger.debug(f"평균 밝기: {brightness:.1f} → {'블랙' if is_black else '정상'}")
        return is_black
