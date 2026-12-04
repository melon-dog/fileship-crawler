import logging
from .colors import WHITE, RESET

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s - %(message)s",
)

logger = logging.getLogger("fileship-crawler")


def trim(txt: str, trim: int = 24) -> str:
    if len(txt) > trim:
        keep = trim - 3  # for "..."
        start_len = keep // 2
        end_len = keep - start_len
        return f"{txt[:start_len]}...{txt[-end_len:]}"
    else:
        return txt


def hyperlink(txt: str, url: str, color: str = WHITE, max_len: int = 24) -> str:
    return (
        f"\x1b]8;;{url}\x1b\\"
        f"{color}{trim(txt,max_len)}"
        f"\x1b]8;;\x1b\\"
        f"{RESET}"
    )
