import logging
import sys

from app.config.settings import get_settings


def setup_logging() -> None:
    """Khoi tao logging theo dinh dang thong nhat toan he thong."""

    settings = get_settings()
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
        force=True,
    )
