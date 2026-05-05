"""
pytest 공통 Fixture
- 모든 테스트에서 공유하는 드라이버/컨트롤러/검증기를 여기서 생성
- 테스트 코드는 비즈니스 로직에만 집중할 수 있음
"""
import pytest
from utils.config_loader import load_config
from drivers.adb_driver import ADBDriver
from drivers.adb_session import ADBSession
from drivers.capture_driver import CaptureDriver
from drivers.remote_control import RemoteControl
from drivers.appium_driver import AppiumDriver
from controllers.file_controller import FileController
from controllers.channel_controller import ChannelController
from controllers.channel_limit_controller import ChannelLimitController
from verifiers.boot_verifier import BootVerifier
from verifiers.image_verifier import ImageVerifier
from verifiers.channel_verifier import ChannelVerifier
from verifiers.standby_verifier import StandbyVerifier


@pytest.fixture(scope="session")
def config():
    """전역 설정 로드"""
    return load_config()


@pytest.fixture(scope="session")
def device_id(config):
    """디바이스 ID (settings.yaml에서 가져옴)"""
    return config["stb"]["device"][0]["device_id"]


@pytest.fixture(scope="session")
def adb(device_id):
    """ADB 드라이버 (루트, 리부팅 등 세션 밖 명령용)"""
    return ADBDriver(device_id)


@pytest.fixture(scope="function")
def session(device_id):
    """
    ADB 셸 세션.
    각 테스트 함수마다 새 세션 생성 → 테스트 끝나면 자동 종료.
    """
    sess = ADBSession(device_id)
    yield sess
    sess.close()


@pytest.fixture(scope="function")
def file_controller(session):
    """파일 관리 컨트롤러"""
    return FileController(session)


@pytest.fixture(scope="function")
def boot_verifier(session, config):
    """부팅 검증기"""
    return BootVerifier(session, config)


@pytest.fixture(scope="function")
def appium(config):
    """Appium WebDriver 세션 — 테스트 종료 시 자동 종료"""
    driver = AppiumDriver(config)
    yield driver.get()
    driver.quit()


@pytest.fixture(scope="function")
def remote(adb):
    """리모컨 (ADB keyevent)"""
    return RemoteControl(adb)


@pytest.fixture(scope="function")
def channel_limit_ctrl(appium, remote):
    """시청 채널 제한 컨트롤러"""
    return ChannelLimitController(appium, remote)


@pytest.fixture(scope="session")
def capture(config):
    """캡처보드 드라이버 — 세션 종료 시 자동 해제"""
    cap = CaptureDriver(device_index=config["capture"]["device_index"])
    yield cap
    cap.release()


@pytest.fixture(scope="session")
def ch_verifier(capture, config):
    """채널 전환 검증기"""
    img_verifier = ImageVerifier(
        black_screen_threshold=config["verify"]["black_screen_threshold"]
    )
    return ChannelVerifier(capture, img_verifier, config)


@pytest.fixture(scope="function")
def channel_ctrl(adb, remote):
    """채널 이동 컨트롤러"""
    return ChannelController(remote, adb)


@pytest.fixture(scope="function")
def standby_verifier(session, capture, config):
    """대기/동작 모드 전환 검증기"""
    img_verifier = ImageVerifier(
        black_screen_threshold=config["verify"]["black_screen_threshold"]
    )
    return StandbyVerifier(session, capture, img_verifier, config)
