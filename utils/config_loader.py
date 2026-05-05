"""
설정 파일 로더
config/settings.yaml 을 읽어서 딕셔너리로 반환합니다.
"""
import os
import yaml


def load_config(config_path=None):
    """
    YAML 설정 파일을 읽어서 딕셔너리로 반환.
    
    사용법:
        config = load_config()
        device_id = config["stb"]["device_id"]
    """
    if config_path is None:
        # 프로젝트 루트 기준으로 config/settings.yaml 찾기
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        config_path = os.path.join(project_root, "config", "settings.yaml")

    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)
