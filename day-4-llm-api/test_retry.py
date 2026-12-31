
import logging
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception,
    before_sleep_log
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Simulated429Error(Exception):
    pass

def should_retry(exception):
    return isinstance(exception, Simulated429Error)

attempts = 0

@retry(
    retry=retry_if_exception(should_retry),
    stop=stop_after_attempt(4),
    wait=wait_exponential(multiplier=1, min=1, max=8),
    before_sleep=before_sleep_log(logger, logging.WARNING),
    reraise=True
)
def test_function():
    global attempts
    attempts += 1

    print("Attempt:", attempts)

    if attempts < 4:
        raise Simulated429Error("Simulated rate limit error")

    return "Retry test successful!"

print(test_function())
