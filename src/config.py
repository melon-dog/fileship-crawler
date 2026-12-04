from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).parent
load_dotenv(BASE_DIR.parent / ".env")

DATA_DIR = BASE_DIR / "data"
STATE_FILE = DATA_DIR / "crawler.json"
ERRORS_FILE = DATA_DIR / "crawler_errors.json"
IPFS_LOST_FILE = DATA_DIR / "lost_ipfs_cids.json"
IPFS_GATEWAY = "https://ipfs.fileship.xyz/"
MAX_RETRIES_PER_CID = 10
MAX_RETRIES_IN_A_ROW = 1024
LOCK_TIME = 10
