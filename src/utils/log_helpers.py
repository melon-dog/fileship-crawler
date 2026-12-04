from utils.logger import logger, hyperlink, trim
from utils.colors import RESET, GREEN, BLUE, RED, YELLOW, CYAN


def found_log(token_id, token_cid, ipfs_url):
    logger.info(
        f"{GREEN}[{token_id}]{RESET} -> {hyperlink(token_cid, ipfs_url)} -> [FOUND]"
    )


def skiping_lost_log(token_cid):
    logger.info(f"{YELLOW}[{trim(token_cid)}]{RESET} -> [SKIP]")


def saving_log(token_id, token_cid, ipfs_url):
    logger.info(
        f"{BLUE}[{token_id}]{RESET} -> {hyperlink(token_cid, ipfs_url)} -> [SAVING]"
    )


def save_log(token_id, token_cid, ipfs_url):
    logger.info(
        f"{GREEN}[{token_id}]{RESET} -> {hyperlink(token_cid, ipfs_url)} -> [SAVED]"
    )


def rate_limit_log(token_id, ipfs_url):
    logger.warning(
        f"{hyperlink(f'[{token_id}]', ipfs_url, YELLOW)} -> 429 -> [NOT SAVED]"
    )


def error_log(token_id, ipfs_url, status_code):
    logger.error(
        f"{hyperlink(f'[{token_id}]', ipfs_url, RED)} -> {status_code} -> [NOT SAVED]"
    )


def confirmation_error_log(token_id, ipfs_url, exception):
    logger.error(
        f"{hyperlink(f'[{token_id}]', ipfs_url, RED)} -> {exception} [NOT SAVED]"
    )


def found_log_retry(token_cid, ipfs_url):
    logger.info(f"{hyperlink(f'[{token_cid}]', ipfs_url, GREEN)} -> [FOUND ON RETRY]")


def save_log_retry(token_cid, ipfs_url):
    logger.info(f"{hyperlink(f'[{token_cid}]', ipfs_url, GREEN)} -> [SAVED ON RETRY]")


def saving_log_retry(token_cid, ipfs_url):
    logger.info(f"{hyperlink(f'[{token_cid}]', ipfs_url, BLUE)} -> [SAVING]")


def rate_limit_log_retry(token_cid, ipfs_url):
    logger.warning(f"{hyperlink(f'[{token_cid}]', ipfs_url, YELLOW)} -> 429 ON RETRY")


def error_log_retry(token_cid, ipfs_url, status_code):
    logger.error(
        f"{hyperlink(f'[{token_cid}]', ipfs_url, RED)} -> {status_code} ON RETRY"
    )


def confirmation_error_log_retry(token_cid, ipfs_url, exception):
    logger.error(
        f"{hyperlink(f'[{token_cid}]', ipfs_url, RED)} -> {exception} ON RETRY"
    )
