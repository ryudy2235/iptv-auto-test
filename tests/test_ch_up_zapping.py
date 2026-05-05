"""
채널 이동 테스트 - 시나리오 1: CH_UP 연속 이동
- CH_UP을 N회 반복하며 매 전환마다 블랙스크린 기준으로 PASS/FAIL 판정
"""
import allure


@allure.feature("채널 이동")
@allure.story("CH_UP 연속 이동")
class TestChUpZapping:

    def test_ch_up_zapping(self, channel_ctrl, ch_verifier, config):
        """CH_UP N회 반복 - 블랙스크린 지속 시간으로 PASS/FAIL 판정"""
        count = config["channel_change"]["ch_up_count"]
        fail_list = []

        for i in range(count):
            with allure.step(f"CH_UP {i + 1}/{count}"):
                channel_ctrl.remote.press("CH_UP", wait_after=0.1)
                result = ch_verifier.verify(
                    fail_screenshot_path=f"reports/fail_chup_{i + 1}.png"
                )

                allure.attach(
                    result.details,
                    name=f"결과 {i + 1}",
                    attachment_type=allure.attachment_type.TEXT
                )

                if not result.passed:
                    fail_list.append(i + 1)
                    if result.fail_frame_path:
                        with open(result.fail_frame_path, "rb") as f:
                            allure.attach(
                                f.read(),
                                name=f"fail_chup_{i + 1}.png",
                                attachment_type=allure.attachment_type.PNG
                            )

        assert not fail_list, (
            f"CH_UP {count}회 중 {len(fail_list)}회 실패 "
            f"(실패 회차: {fail_list})"
        )
