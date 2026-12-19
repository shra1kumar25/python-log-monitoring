
import logging
import time
from logging.handlers import RotatingFileHandler

from fastapi import FastAPI, Request

# Configure rotating API logs
logger = logging.getLogger("api")
logger.setLevel(logging.INFO)
logger.propagate = False

if not logger.handlers:
    handler = RotatingFileHandler(
        "api.log",
        maxBytes=1024 * 1024,
        backupCount=3
    )

    handler.setFormatter(
        logging.Formatter(
            "%(asctime)s - %(levelname)s - %(message)s"
        )
    )

    logger.addHandler(handler)

app = FastAPI(title="Log Monitoring API")


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()

    logger.info(
        f"Incoming request: {request.method} {request.url.path}"
    )

    try:
        response = await call_next(request)

        duration = time.time() - start_time

        logger.info(
            f"Response: {response.status_code} | "
            f"Duration: {duration:.4f} seconds"
        )

        return response

    except Exception:
        duration = time.time() - start_time

        logger.exception(
            f"Unhandled exception: {request.method} "
            f"{request.url.path} | "
            f"Duration: {duration:.4f} seconds"
        )

        raise


@app.get("/")
def home():
    return {"message": "Log Monitoring API is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}

