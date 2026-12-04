import os
import time
from typing import Callable
from wayback_utils import WayBack, WayBackSave, WayBackStatus

from config import LOCK_TIME

UNKNOWN_ERROR = 600
wayback = WayBack(
    os.getenv("ARCHIVE_ACCESS"), os.getenv("ARCHIVE_SECRET"), "fileship-crawler/1.0"
)


def __save_wrapper(
    url: str,
    on_success: Callable[[WayBackStatus], None],
    on_error: Callable[[WayBackStatus], None],
    is_retry: bool,
    timeout: int,
) -> WayBackSave:
    """INTERNAL USE ONLY: Do not call this function directly."""

    def __on_result(result: WayBackStatus):
        if result.status == "error":
            on_error(result)
        if result.status == "success":
            on_success(result)

    save = wayback.save(
        url,
        timeout,
        skip_first_archive=True,
        delay_wb_availability=False,
        force_get=(not is_retry),
        capture_outlinks=False,
        if_not_archived_within=31536000,  # 1 Year
        on_result=__on_result,
    )

    return save


def save(
    url: str,
    on_success: Callable[[WayBackStatus], None],
    on_error: Callable[[WayBackStatus], None],
    is_retry: bool,
    timeout: int = 300,
) -> WayBackSave:
    # Esto nos asegura nunca superar las 12/minuto.
    time.sleep(6 + (time.monotonic() % 1))

    try:
        return __save_wrapper(url, on_success, on_error, is_retry, timeout)
    except Exception:
        return WayBackSave(
            {"message": "Unknown error occurred while trying to save the URL."},
            UNKNOWN_ERROR,
        )


def indexed(url: str, timeout: int = 300) -> bool:
    return wayback.indexed(url, timeout)
