"""
ADB 셸 세션 드라이버
- 기존 ADBSession.py를 프레임워크에 통합
- adb shell 프로세스를 하나 열어두고 명령을 반복 실행
"""
import subprocess
from utils.logger import setup_logger

logger = setup_logger("adb_session")


class ADBSession:
    """
    ADB shell 세션을 유지하며 명령을 실행하는 드라이버.
    
    매번 adb shell을 새로 여는 대신, 하나의 프로세스를 열어두고
    stdin으로 명령을 보내서 오버헤드를 줄입니다.
    
    사용법:
        session = ADBSession("13130014500028")
        result = session.run("ls /data")
        session.close()
    """

    def __init__(self, device_id: str):
        self.device_id = device_id
        self.process = subprocess.Popen(
            ["adb", "-s", self.device_id, "shell"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            encoding="utf-8",
            errors="ignore"
        )
        logger.info(f"[{device_id}] ADB 세션 시작")

    def run(self, cmd: str) -> str:
        """
        ADB shell 내에서 명령 실행 후 결과 반환.
        __END_OF_CMD__ 구분자로 출력 끝을 판별합니다.
        """
        self.process.stdin.write(f"{cmd}; echo __END_OF_CMD__\n")
        self.process.stdin.flush()

        output = []
        while True:
            line = self.process.stdout.readline().strip()
            if "__END_OF_CMD__" in line:
                break
            if line:
                output.append(line)

        result = "\n".join(output)
        logger.debug(f"[{self.device_id}] cmd: {cmd} → {result[:100]}")
        return result

    def close(self):
        """세션 종료"""
        if self.process:
            self.process.terminate()
            logger.info(f"[{self.device_id}] ADB 세션 종료")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
