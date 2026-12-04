from utils import wayback
from utils import connection
import crawler_state as state
from wayback_utils import WayBackStatus
from utils.logger import logger
from utils.log_helpers import (
    found_log_retry,
    save_log_retry,
    saving_log_retry,
    rate_limit_log_retry,
    error_log_retry,
    confirmation_error_log_retry,
)
from utils.colors import RESET, YELLOW
from config import IPFS_GATEWAY, MAX_RETRIES_PER_CID, MAX_RETRIES_IN_A_ROW


def retry(cid):
    connection.wait_up()
    ipfs_url = f"{IPFS_GATEWAY}{cid}"

    retry_count = state.get_retry_count(cid)
    state.increment_retry(cid)

    logger.info(f"Retrying ({retry_count}/{MAX_RETRIES_PER_CID}) -> {YELLOW}{cid}{RESET}")
    aditional_message = None

    if wayback.indexed(ipfs_url):
        state.remove_error(cid)
        found_log_retry(cid, ipfs_url)
        return

    def on_error(result: WayBackStatus):
        exception = "unknown error"

        if aditional_message is not None:
            exception = aditional_message

        if result is not None and result.status_ext is not None:
            exception = result.status_ext
            if aditional_message is not None:
                exception = exception + " - " + aditional_message
                
        confirmation_error_log_retry(cid, ipfs_url, exception)

    def on_success(result: WayBackStatus):
        save_log_retry(cid, ipfs_url)
        state.remove_error(cid)

    save = wayback.save(ipfs_url, on_success, on_error, True)
    if save.message is not None:
        aditional_message = save.message

    match save.status_code:
        case status_code if status_code < 400:
            saving_log_retry(cid, ipfs_url)
        case 429:
            rate_limit_log_retry(cid, ipfs_url)
            # Este 429 seguramente no sea un rate limit, si no una pagina ya guardada muchas veces o hace poco.
        case status_code:
            error_log_retry(cid, ipfs_url, status_code)


def retry_errors():
    errors = state.get_errors()
    retries_count = 0
    for cid in errors:
        retry(cid)
        retries_count += 1
        if retries_count >= MAX_RETRIES_IN_A_ROW:
            logger.info(f"Reached max retries in a row ({MAX_RETRIES_IN_A_ROW}). Pausing...")
            break
