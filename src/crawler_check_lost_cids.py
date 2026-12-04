import json
import time
import requests
import crawler_state as state
from config import IPFS_GATEWAY


def main():
    cids = state.get_lost_ipfs_cids()
    errors = []

    for cid in cids:
        url = f"{IPFS_GATEWAY}{cid}"
        time.sleep(1)
        try:
            response = requests.get(url, timeout=10)
            print(f"{url} {response.status_code}")
            response.raise_for_status()
        except Exception:
            print(f"{url} ERROR")
            if cid not in errors:
                errors.append(cid)

    with open("crawler_check_lost_cids_OUTPUT.json", "w", encoding="utf-8") as f:
        json.dump(errors, f, indent="\t")


if __name__ == "__main__":
    main()
