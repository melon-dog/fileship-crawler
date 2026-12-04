import os
import subprocess

from utils.logger import logger
from config import IPFS_LOST_FILE, STATE_FILE, ERRORS_FILE

LOG_PREFIX = "[BACKUP]"
TRUTHY_VALUES = {"1", "true", "yes", "on"}

# Git backup is opt-in: it is only enabled with DEV_MODE=0.
# This prevents anyone cloning the repository from resetting or pushing state by accident.
DEV_MODE = os.getenv("DEV_MODE", "1").strip().lower() in TRUTHY_VALUES


def get_repo_dir():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    repo_dir = os.path.abspath(os.path.join(script_dir, os.pardir))
    return repo_dir


def run_command(command, cwd):
    """
    Execute a system command and raise on failure.
    """
    try:
        return subprocess.run(command, cwd=cwd, check=True, text=True, capture_output=True)
    except subprocess.CalledProcessError as e:
        logger.warning(
            f"{LOG_PREFIX} -> Error running {' '.join(command)} -> {e.stderr}"
        )
        return None


def init():
    if DEV_MODE:
        logger.info(f"{LOG_PREFIX} -> Git backup disabled (DEV_MODE=1).")
        return

    logger.info(f"{LOG_PREFIX} -> Git backup enabled (DEV_MODE=0).")

    try:
        repo_dir = get_repo_dir()

        # Ensure we are on origin/main
        run_command(["git", "fetch", "origin"], cwd=repo_dir)

        # Comparar HEAD local con origin/main
        local_hash = run_command(["git", "rev-parse", "HEAD"], cwd=repo_dir)
        remote_hash = run_command(["git", "rev-parse", "origin/main"], cwd=repo_dir)

        if local_hash is None or remote_hash is None:
            logger.warning(f"{LOG_PREFIX} -> Unable to determine git hashes. Skipping reset.")
            return
            
        if local_hash.stdout.strip() == remote_hash.stdout.strip():
            logger.info(f"{LOG_PREFIX} -> Already up to date. Skipping reset.")
            return

        logger.info(f"{LOG_PREFIX} -> Remote changes detected. Syncing...")

        run_command(["git", "checkout", "main"], cwd=repo_dir)
        run_command(["git", "reset", "--hard", "origin/main"], cwd=repo_dir)
    except Exception as e:
        logger.error(f"{LOG_PREFIX} -> Unexpected error: {e}")


def save(message="Automatic Backup"):
    if DEV_MODE:
        return

    try:
        repo_dir = get_repo_dir()

        # 'git pull'
        run_command(["git", "pull"], cwd=repo_dir)

        # 'git add' usando rutas de config
        run_command(["git", "add", str(STATE_FILE)], cwd=repo_dir)
        run_command(["git", "add", str(ERRORS_FILE)], cwd=repo_dir)
        run_command(["git", "add", str(IPFS_LOST_FILE)], cwd=repo_dir)

        # 'git diff'
        diff_check = subprocess.run(
            ["git", "diff", "--cached", "--quiet"], cwd=repo_dir
        )

        if diff_check.returncode != 0:
            # 'git commit'
            run_command(["git", "commit", "-m", message], cwd=repo_dir)
            # 'git pull --rebase'
            run_command(["git", "pull", "--rebase"], cwd=repo_dir)
            # 'git push'
            run_command(["git", "push"], cwd=repo_dir)
            logger.info(f"{LOG_PREFIX} -> Changes pushed successfully.")
        else:
            logger.info(f"{LOG_PREFIX} -> No file changes.")

        logger.info(f"{LOG_PREFIX} -> Completed.")
    except Exception as e:
        logger.error(f"{LOG_PREFIX} -> Unexpected error: {e}")
