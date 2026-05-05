"""
대기/동작 모드 전환 테스트
- POWER 키로 대기모드 진입 → 동작모드 복귀 N회 반복
- ADB로 모드 전환 확인, 캡처보드로 AV 출력 확인
"""
import allure


@allure.feature("대기/동작 모드 전환")
class TestStandbyMode:

    def test_power_cycle(self, remote, standby_verifier, config):
        """대기 → 동작 모드 전환 N회 반복"""
        count = config["standby_mode"]["power_cycle_count"]
        fail_list = []

        for i in range(count):
            cycle = i + 1

            with allure.step(f"[{cycle}/{count}] 대기모드 진입"):
                remote.press("POWER", wait_after=1.0)
                standby_result = standby_verifier.verify_standby(cycle=cycle)

                allure.attach(
                    standby_result.details,
                    name=f"대기모드 결과 {cycle}",
                    attachment_type=allure.attachment_type.TEXT
                )

                if not standby_result.passed:
                    fail_list.append({"cycle": cycle, "step": "대기모드 진입",
                                      "details": standby_result.details})
                    continue

            with allure.step(f"[{cycle}/{count}] 동작모드 복귀 및 AV 출력 확인"):
                remote.press("POWER", wait_after=1.0)
                wakeup_result = standby_verifier.verify_wakeup(
                    cycle=cycle,
                    fail_screenshot_path=f"reports/fail_wakeup_{cycle}.png"
                )

                allure.attach(
                    wakeup_result.details,
                    name=f"동작모드 결과 {cycle}",
                    attachment_type=allure.attachment_type.TEXT
                )

                if not wakeup_result.passed:
                    fail_list.append({"cycle": cycle, "step": "동작모드 복귀",
                                      "details": wakeup_result.details})
                    if wakeup_result.fail_frame_path:
                        with open(wakeup_result.fail_frame_path, "rb") as f:
                            allure.attach(
                                f.read(),
                                name=f"fail_wakeup_{cycle}.png",
                                attachment_type=allure.attachment_type.PNG
                            )

        assert not fail_list, (
            f"전원 전환 {count}회 중 {len(fail_list)}회 실패\n" +
            "\n".join([f"  {f['cycle']}회차 [{f['step']}]: {f['details']}"
                       for f in fail_list])
        )
