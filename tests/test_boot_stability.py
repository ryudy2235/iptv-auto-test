"""
STB 부팅 안정성 테스트
- 기존 Main_test.py 로직을 프레임워크 구조로 리팩토링
- 폴더 삭제 → 리부팅 → 앱 리로딩 없이 부팅 완료 확인
"""

import allure
import pytest

from drivers.adb_driver import ADBDriver
from drivers.adb_session import ADBSession
from controllers.file_controller import FileController
from verifiers.boot_verifier import BootVerifier
from utils.config_loader import load_config


# 설정에서 삭제 경로 목록 가져오기
raw_config = load_config()
delete_paths = [
    (item["name"], item["path"])
    for item in raw_config["delete_paths"]
]


@allure.feature("부팅 안정성")
@allure.story("폴더 삭제 후 부팅")
class TestBootStability:
    """
    시나리오: 특정 폴더 삭제 후 리부팅 → 앱 리로딩 없이 정상 부팅되는지 확인
    
    기존 Main_test.py의 test_run_scenario와 동일한 흐름:
    1. 루트 권한 확인
    2. 폴더 삭제
    3. 리부팅 명령
    4. 리부팅 체크 (wait-for-device)
    5. 부팅 완료 체크 (앱 PID + 채널 이벤트 + 리로딩 판정)
    """

    @pytest.mark.parametrize("path_name,target_path", delete_paths,
                             ids=[p[0] for p in delete_paths])
    @allure.title("부팅 안정성 테스트 - {path_name}")
    def test_boot_after_delete(self, path_name, target_path, adb, device_id, config):
        """폴더 삭제 후 부팅 안정성 검증"""

        # --- Step 1: 루트 권한 확인 ---
        with allure.step(f"1. 루트 권한 확인"):
            user_type = adb.get_root()
            if user_type == "root":
                allure.dynamic.description(f"현재 권한: {user_type}")

            else :
                allure.dynamic.description(f"현재 권한: {user_type}")
                pytest.fail("root 권한을 획득하지 못해 테스트를 중단합니다.")

        # 세션 열기 (루트 상태에서)
        session = ADBSession(device_id)

        try:
            # --- Step 2: 폴더 삭제 ---
            with allure.step(f"2. 폴더 삭제: {path_name}"):
                file_ctrl = FileController(session)
                deleted = file_ctrl.delete_path(target_path)
                if deleted:
                    allure.dynamic.description(f"{target_path} 폴더 삭제 성공")
                else:
                    allure.dynamic.description(f"{target_path} 폴더 삭제 실패")
                    pytest.fail(f"폴더 삭제 실패: {target_path}")
                    

            # --- Step 3: 리부팅 명령 ---
            with allure.step("3. 리부팅 명령"):
                session.close()  # 리부팅 전 세션 닫기
                rebooted = adb.reboot()
                if rebooted :
                    allure.description("리부팅 명령 성공")

                else :
                    allure.description("리부팅 명령 실패")
                    pytest.fail("리부팅 명령 실패")

            # --- Step 4: 리부팅 체크 (디바이스 재연결 대기) ---
            with allure.step("4. 리부팅 체크"):
                timeout = config["timeouts"]["reboot_wait"]
                connected = adb.wait_for_device(timeout=timeout)
                if connected :
                    allure.description("디바이스 연결 성공")

                else :
                    allure.description("디바이스 연결 실패")
                    pytest.fail(f"디바이스 연결 타임아웃 ({timeout}초)")

            # --- Step 5: 부팅 완료 체크 ---
            with allure.step("5. 부팅 완료 체크"):
                # 새 세션으로 부팅 검증
                session = ADBSession(device_id)
                verifier = BootVerifier(session, config)
                boot_result = verifier.verify_boot()

                # 앱별 결과 allure 첨부
                for app_name, app_info in boot_result.app_results.items():
                    status = "Pass" if app_info["started"] else "Fail"
                    with allure.step(f"{app_name} 앱 실행 여부: {status}"):
                        if app_info.get("reloaded"):
                            with allure.step(f"{app_name} 앱 리로딩 발생") :
                                pass
                
                assert boot_result.passed, boot_result.details

        finally:
            session.close()
