import time
import requests
from .logger import logger


def up(timeout: int = 3) -> bool:
    try:
        netcheck = requests.head("https://www.google.com", timeout=timeout)
        return netcheck.status_code < 400
    except requests.RequestException:
        return False


def down(timeout: int = 3) -> bool:
    return not up(timeout)


def wait_up():
    while not up():
        logger.warning("No Internet connection. Retrying in 5 seconds...")
        time.sleep(5)
