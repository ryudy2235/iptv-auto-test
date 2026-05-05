"""
시청 채널 제한 테스트

test_01  설정 진입 후 초기 개수 0개 확인
"""
import allure


@allure.feature("시청 채널 제한")
class TestChannelLimit:

    @allure.story("초기 상태 확인")
    @allure.title("설정 진입 후 시청 채널 제한 개수 0개 확인")
    def test_01_initial_count_is_zero(self, channel_limit_ctrl):
        with allure.step("설정 화면 진입"):
            channel_limit_ctrl.enter_settings()

        with allure.step("시청 채널 제한 개수 확인"):
            count = channel_limit_ctrl.get_restriction_count()
            assert count == "0개", f"초기 개수가 0개가 아님: {count}"
