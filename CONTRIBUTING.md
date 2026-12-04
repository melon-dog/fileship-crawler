# Contributing

## Development setup

```bash
git clone https://github.com/melon-dog/fileship-crawler.git
cd fileship-crawler
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
```

Add your Internet Archive S3 keys to `.env`. Keep `DEV_MODE=1` in any local
checkout: with `DEV_MODE=0` the crawler resets tracked files to `origin/main`
and pushes state commits.

## Tests

```bash
pytest
```

## Pull requests

- Keep changes focused and explain the motivation.
- Run `pytest` before opening a pull request.
- Do not commit `.env`, credentials, or unrelated runtime state changes.
- Update the README when behavior or configuration changes.
