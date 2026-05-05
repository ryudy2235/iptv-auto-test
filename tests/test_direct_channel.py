"""
채널 이동 테스트 - 시나리오 2: 채널 번호 직접 입력
- yaml의 test_channels 목록 채널마다 독립적으로 PASS/FAIL 판정
"""
import pytest
import allure
from utils.config_loader import load_config

_config = load_config()
_test_channels = [ch["num"] for ch in _config.get("test_channels", [])]


@allure.feature("채널 이동")
@allure.story("채널 번호 직접 입력")
class TestDirectChannel:

    @pytest.mark.parametrize("channel_num", _test_channels)
    def test_direct_channel(self, channel_ctrl, ch_verifier, channel_num):
        """채널 번호 입력 후 블랙스크린 지속 시간으로 PASS/FAIL 판정"""
        with allure.step(f"채널 {channel_num} 입력"):
            channel_ctrl.go_to_channel(channel_num, wait_after=0)
            result = ch_verifier.verify(
                fail_screenshot_path=f"reports/fail_ch{channel_num}.png"
            )

        allure.attach(
            result.details,
            name="결과",
            attachment_type=allure.attachment_type.TEXT
        )

        if not result.passed and result.fail_frame_path:
            with open(result.fail_frame_path, "rb") as f:
                allure.attach(
                    f.read(),
                    name=f"fail_ch{channel_num}.png",
                    attachment_type=allure.attachment_type.PNG
                )

        assert result.passed, f"채널 {channel_num} 이동 실패: {result.details}"
