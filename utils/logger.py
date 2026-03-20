"""
Logger utility - Ghi log hoạt động bot
"""

import logging
import os
from datetime import datetime

# Tạo thư mục logs
log_dir = os.path.join(os.path.dirname(__file__), "..", "data")
os.makedirs(log_dir, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(log_dir, "bot.log"), encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("MessengerBot")


def log_info(msg: str):
    logger.info(msg)


def log_error(msg: str):
    logger.error(msg)


def log_warning(msg: str):
    logger.warning(msg)
