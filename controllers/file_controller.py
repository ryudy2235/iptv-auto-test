"""
파일 관리 컨트롤러
- STB 내부 파일/폴더 삭제 등
- 기존 File_manager.py 로직 통합
"""
from drivers.adb_session import ADBSession
from utils.logger import setup_logger

logger = setup_logger("file_controller")


class FileController:
    """STB 파일시스템 조작"""

    def __init__(self, session: ADBSession):
        self.session = session

    def delete_path(self, path: str) -> bool:
        """
        STB 내부 경로(파일/폴더) 삭제.
        
        Args:
            path: 삭제할 경로
            
        Returns:
            True: 삭제 성공 / False: 삭제 실패
        """
        logger.info(f"폴더 삭제 시도: {path}")
        cmd = f"rm -rf {path} && [ ! -d {path} ] && echo DELETED || echo STILL_EXISTED"
        result = self.session.run(cmd)

        if result.strip() == "DELETED":
            logger.info(f"폴더 삭제 성공: {path}")
            return True
        else:
            logger.error(f"폴더 삭제 실패: {path} → {result}")
            return False

    def path_exists(self, path: str) -> bool:
        """경로 존재 여부 확인"""
        cmd = f"[ -e {path} ] && echo EXISTS || echo NOT_FOUND"
        result = self.session.run(cmd)
        return result.strip() == "EXISTS"

    def list_dir(self, path: str) -> str:
        """디렉토리 목록 조회"""
        return self.session.run(f"ls -la {path}")
