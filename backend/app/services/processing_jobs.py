import time


def run_with_retries(operation, max_attempts: int = 3, delay_seconds: float = 0.0):
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")
    last_error = None
    for attempt in range(max_attempts):
        try:
            return operation()
        except Exception as exc:
            last_error = exc
            if attempt + 1 < max_attempts and delay_seconds > 0:
                time.sleep(delay_seconds)
    raise last_error
