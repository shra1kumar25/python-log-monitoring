import logging
from logging.handlers import RotatingFileHandler

logger = logging.getLogger("MyApplication")
logger.setLevel(logging.INFO)

handler = RotatingFileHandler(
    "application.log",
    maxBytes=1024,
    backupCount=3
)

formatter = logging.Formatter(
    "%(asctime)s - %(levelname)s - %(message)s"
)

handler.setFormatter(formatter)
logger.addHandler(handler)

for i in range(100):
    logger.info(f"Application event number {i}")

print("Log rotation completed!")
