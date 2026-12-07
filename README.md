# fileship-crawler

[![Tests](https://github.com/melon-dog/fileship-crawler/actions/workflows/tests.yml/badge.svg)](https://github.com/melon-dog/fileship-crawler/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An automated crawler that archives Tezos NFT content to the Internet Archive
(Wayback Machine) through Fileship's IPFS gateway.

## Purpose

The crawler walks Tezos tokens in ascending order, extracts their IPFS CIDs, and
asks the Internet Archive to capture the corresponding Fileship gateway URLs.
Progress and failures are persisted so the process can run continuously and
resume after a restart.

## How it works

1. Fetch a batch of tokens from TzKT, starting after the last processed token ID.
2. Extract the IPFS CID from `artifactUri`.
3. Resolve the token metadata through objkt's GraphQL API and extract its CID.
4. Skip CIDs in the lost list and URLs already indexed by the Wayback Machine.
5. Archive missing URLs through the Internet Archive SPN2 API.
6. Persist progress after every token and retry failed CIDs periodically.

## Requirements

- Python 3.10+ (3.11+ recommended)
- Internet Archive S3 access and secret keys:
  https://archive.org/account/s3.php
- Git push access to the repository only if you enable the optional state backup

## Setup

```bash
git clone https://github.com/melon-dog/fileship-crawler.git
cd fileship-crawler
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and add your Internet Archive credentials.

## Environment variables

| Variable | Required | Description |
|---|---|---|
| `ARCHIVE_ACCESS` | Yes | Internet Archive S3 access key |
| `ARCHIVE_SECRET` | Yes | Internet Archive S3 secret key |
| `DEV_MODE` | No | `1` (default) disables the Git state backup. `0` enables it for production. |

`DEV_MODE=0` is intended only for the machine that owns the crawl state. With it
enabled, the crawler resets tracked files to `origin/main` at startup and commits
and pushes state after every batch. See [Git state backup](#git-state-backup).

## Usage

Run the main crawler from the `src` directory:

```bash
cd src
python crawler.py
```

It runs continuously, sleeps 10 seconds at startup, and waits until network
connectivity is available before processing.

### Auxiliary scripts

```bash
# Check whether CIDs in the lost list are reachable again
cd src
python crawler_check_lost_cids.py

# Manually retry failed CIDs
cd src
python -c "from crawler_retry import retry_errors; retry_errors()"
```

`crawler_check_lost_cids.py` writes `crawler_check_lost_cids_OUTPUT.json` in the
current directory (ignored by Git).

## Configuration

Runtime constants live in `src/config.py`:

| Setting | Value |
|---|---|
| IPFS gateway | `https://ipfs.fileship.xyz/` |
| TzKT batch size | 101 tokens per request |
| TzKT / objkt request timeout | 10 seconds |
| Error retry interval | 11 hours |
| Max retries per CID | 10 |
| Max retries in a row | 1024 |
| Wayback request delay | ~6 seconds (max 12 requests/minute) |

## Git state backup

The runtime state is tracked in Git:

- `src/data/crawler.json`
- `src/data/crawler_errors.json`
- `src/data/lost_ipfs_cids.json`

The backup is **opt-in**. When `DEV_MODE=0`:

1. At startup, the crawler fetches `origin` and runs `git reset --hard
   origin/main` if the local checkout differs.
2. After each batch, it commits the state files and pushes to `origin/main`.

This was designed for a single long-running deployment that also serves as an
off-device backup. Do not enable it in a fork or development checkout, and do
not run multiple writers against the same remote without coordinating them.

## Persistent data

- `src/data/crawler.json`: last processed token ID and processed count.
- `src/data/crawler_errors.json`: failed CIDs with their retry count.
- `src/data/lost_ipfs_cids.json`: CIDs considered permanently inaccessible.

This repository ships with live crawl state. To start from scratch, replace the
contents of those files with:

`src/data/crawler.json`:

```json
{"last_id": 0, "count": 0}
```

`src/data/crawler_errors.json`:

```json
{}
```

`src/data/lost_ipfs_cids.json`:

```json
[]
```

## Project structure

```
src/
├── crawler.py                    # Main loop
├── crawler_backup.py             # Optional Git state backup
├── crawler_retry.py              # Failed CID retries
├── crawler_check_lost_cids.py    # Lost CID availability check
├── crawler_state.py              # Persistent state with file locking
├── config.py                     # Paths and runtime constants
├── data/                         # Live crawl state
├── tests/                        # Unit tests
└── utils/
    ├── tezos.py                  # TzKT and objkt API access
    ├── wayback.py                # Internet Archive interface
    ├── connection.py             # Connectivity checks
    ├── logger.py                 # Logging helpers
    ├── log_helpers.py            # Crawler-specific log messages
    └── colors.py                 # Terminal colors
```

## Testing

```bash
pip install -r requirements-dev.txt
pytest
```

Tests use `tmp_path` and mocks, so they do not need Internet Archive
credentials or network access.

## Deployment

The crawler is designed to run 24/7, for example on a Raspberry Pi 5. Use a
process manager such as systemd with `Restart=always`. On the production host:

- Set `DEV_MODE=0` in `.env` if you want Git-backed state.
- Make sure the checkout has push credentials for `origin`.
- Keep a single writer per remote to avoid Git conflicts.

## GitHub Actions

- **Re-fetch failed CIDs** (`auto-retry-archive-errors.yml`): on each push to
  `main`, checks failed CIDs against the IPFS gateway and caches successful ones.
- **Tests** (`tests.yml`): runs the unit tests on Python 3.11 and 3.13.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).

## Disclaimer

This project archives publicly available content. Respect the terms of service
and rate limits of the Internet Archive, TzKT, objkt, and Fileship.
