import logging

from app.core.paths import LOG_PATH, ensure_portable_dirs


def configure_logging() -> None:
    ensure_portable_dirs()
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
        handlers=[
            logging.FileHandler(LOG_PATH, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )
