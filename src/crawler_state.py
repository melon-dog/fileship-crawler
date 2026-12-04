import uuid
import json
from utils.logger import logger
from filelock import FileLock
from config import (
    DATA_DIR,
    STATE_FILE,
    ERRORS_FILE,
    IPFS_LOST_FILE,
    LOCK_TIME,
    MAX_RETRIES_PER_CID,
    MAX_RETRIES_IN_A_ROW,
)


def __ensure_data_dir():
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def __read_json(path, default):
    """Reads and parses JSON; returns `default` on error."""
    lock = FileLock(f"{path}.lock", timeout=LOCK_TIME)
    try:
        with lock:
            if not path.exists():
                return default
            with path.open("r") as f:
                return json.load(f)
    except Exception as e:
        logger.error(f"Error reading {path}: {e}")
        return default


def __write_json(path, data):
    """Writes JSON atomically using a temporary file."""
    lock = FileLock(f"{path}.lock", timeout=LOCK_TIME)
    try:
        import uuid

        unique_id = uuid.uuid4().hex
        temp = path.with_suffix(f"{path.suffix}.{unique_id}.tmp")
        with lock:
            with temp.open("w") as f:
                json.dump(data, f, indent="\t")
            temp.replace(path)
    except Exception as e:
        logger.error(f"Error writing {path}: {e}")


def load() -> tuple[int, int]:
    """Returns (last_id, count) from the persisted state."""
    __ensure_data_dir()
    data = __read_json(STATE_FILE, {})
    return data.get("last_id", 0), data.get("count", 0)


def save(last_id: int, count: int) -> None:
    """Saves the state (last_id and count)."""
    __ensure_data_dir()
    __write_json(
        STATE_FILE,
        {"last_id": last_id, "count": count},
    )


def get_errors() -> list[str]:
    """Reads the list of error CIDs."""
    __ensure_data_dir()
    errors_data = __read_json(ERRORS_FILE, {})
    return list(errors_data.keys())


def add_error(cid: str) -> None:
    """Adds a CID to the error list with initial count of 1."""
    __ensure_data_dir()
    errors_data = __read_json(ERRORS_FILE, {})

    if cid not in errors_data:
        errors_data[cid] = 1
        __write_json(ERRORS_FILE, errors_data)


def increment_retry(cid: str) -> None:
    """Increments retry count for a CID and moves to lost if limit exceeded."""
    __ensure_data_dir()
    errors_data = __read_json(ERRORS_FILE, {})

    if cid in errors_data:
        errors_data[cid] += 1

        # Move to lost CIDs if max retries exceeded
        if errors_data[cid] > MAX_RETRIES_PER_CID:
            _move_to_lost_cids(cid)
            del errors_data[cid]

        __write_json(ERRORS_FILE, errors_data)


def remove_error(cid: str) -> None:
    """Removes a CID from the error list if it exists."""
    __ensure_data_dir()
    errors_data = __read_json(ERRORS_FILE, {})

    if cid in errors_data:
        del errors_data[cid]
        __write_json(ERRORS_FILE, errors_data)


def get_lost_ipfs_cids() -> list[str]:
    """Reads the list of lost IPFS CIDs."""
    __ensure_data_dir()
    return __read_json(IPFS_LOST_FILE, [])


def _move_to_lost_cids(cid: str) -> None:
    """Moves a CID to the lost CIDs list."""
    lost_cids = get_lost_ipfs_cids()
    if cid not in lost_cids:
        lost_cids.append(cid)
        __write_json(IPFS_LOST_FILE, lost_cids)
        logger.info(f"Moved CID to lost list after {MAX_RETRIES_PER_CID} retries: {cid}")


def get_retry_count(cid: str) -> int:
    """Gets the retry count for a specific CID."""
    __ensure_data_dir()
    errors_data = __read_json(ERRORS_FILE, {})
    return errors_data.get(cid, 0)
