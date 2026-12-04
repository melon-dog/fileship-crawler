import time
from utils import tezos
from utils import wayback
from utils import connection
import crawler_state as state
import crawler_backup as backup
from crawler_retry import retry_errors
from wayback_utils import WayBackStatus
from utils.logger import logger
from utils.log_helpers import (
    found_log,
    skiping_lost_log,
    saving_log,
    save_log,
    rate_limit_log,
    error_log,
    confirmation_error_log,
)
from utils.colors import CYAN, RESET

from config import IPFS_GATEWAY


def process_nft(token_id, token_cid, lost_cids, log_subfix=""):

    if token_cid is None:
        return

    connection.wait_up()
    ipfs_url = f"{IPFS_GATEWAY}{token_cid}"
    logger.info(f"Processing {log_subfix} -> {CYAN}{token_cid}{RESET}")
    aditional_message = None

    if token_cid in lost_cids:
        skiping_lost_log(token_cid)
        return

    if wayback.indexed(ipfs_url):
        found_log(token_id, token_cid, ipfs_url)
        return

    def on_success(result: WayBackStatus):
        save_log(token_id, token_cid, ipfs_url)

    def on_error(result: WayBackStatus):
        exception = "unknown error"

        if aditional_message is not None:
            exception = aditional_message

        if result is not None and result.status_ext is not None:
            exception = result.status_ext
            if aditional_message is not None:
                exception = exception + " - " + aditional_message

        confirmation_error_log(token_id, ipfs_url, exception)
        state.add_error(token_cid)

    save = wayback.save(ipfs_url, on_success, on_error, False)
    if save.message is not None:
        aditional_message = save.message

    match save.status_code:
        case status_code if status_code < 400:
            saving_log(token_id, token_cid, ipfs_url)
        case 429:
            state.add_error(token_cid)
            rate_limit_log(token_id, ipfs_url)
            # Este 429 seguramente no sea un rate limit, si no una pagina ya guardada muchas veces o hace poco.
        case status_code:
            state.add_error(token_cid)
            error_log(token_id, ipfs_url, status_code)


def main():

    time.sleep(10)  # Waiting for the system to start
    connection.wait_up()
    backup.init()

    last_processed_id, processed_count = state.load()
    logger.info(f"Starting processing from ID: {last_processed_id}")

    current_time = time.time()
    last_retry_time = current_time

    while True:
        try:
            nfts = tezos.fetch_tokens(last_processed_id)

            lost_cids = state.get_lost_ipfs_cids()
            current_time = time.time()

            # Run retry_errors only once every 11 hours (X * 3600 seconds)
            if current_time - last_retry_time >= (11 * 3600):
                retry_errors()
                last_retry_time = current_time

            for nft in nfts:
                nft_id, nft_cid, nft_metadata_cid = tezos.extract_token_data(nft)

                process_nft(nft_id, nft_cid, lost_cids)
                process_nft(nft_id, nft_metadata_cid, lost_cids, "Metadata")
                processed_count += 1

                last_processed_id = nft_id
                state.save(last_processed_id, processed_count)

            backup.save(f"{processed_count} ⛵")
            logger.info(f"{processed_count} NFTs processed.")
        except Exception:
            logger.exception(
                "Unexpected error in the main loop. Retrying in 10 seconds..."
            )
            time.sleep(10)


if __name__ == "__main__":
    main()
