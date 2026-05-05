"""
재시도 데코레이터
불안정한 ADB 통신에 대비한 자동 재시도 기능
"""
import time
import functools
from utils.logger import setup_logger

logger = setup_logger("retry")


def retry(max_attempts=3, delay=2, exceptions=(Exception,)):
    """
    실패 시 자동 재시도하는 데코레이터.
    
    사용법:
        @retry(max_attempts=3, delay=2)
        def unstable_function():
            ...
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    logger.warning(
                        f"{func.__name__} 실패 (시도 {attempt}/{max_attempts}): {e}"
                    )
                    if attempt < max_attempts:
                        time.sleep(delay)
            raise last_exception
        return wrapper
    return decorator
