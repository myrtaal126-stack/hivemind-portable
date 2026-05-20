from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
PORTABLE_DIR = PROJECT_ROOT / "portable"
CONFIG_DIR = PORTABLE_DIR / "config"
DATA_DIR = PORTABLE_DIR / "data"
MEMORY_DIR = PORTABLE_DIR / "memory"
LOGS_DIR = PORTABLE_DIR / "logs"
WORKSPACE_DIR = PORTABLE_DIR / "workspace"

SETTINGS_PATH = CONFIG_DIR / "settings.json"
DATABASE_PATH = MEMORY_DIR / "hivemind.sqlite3"
LOG_PATH = LOGS_DIR / "hivemind.log"


def ensure_portable_dirs() -> None:
    for path in (CONFIG_DIR, DATA_DIR, MEMORY_DIR, LOGS_DIR, WORKSPACE_DIR):
        path.mkdir(parents=True, exist_ok=True)
