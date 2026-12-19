import logging
import time

from fastapi import FastAPI, Request

logging.basicConfig(
    filename="api.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger("api")

app = FastAPI(title="Log Monitoring API")


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()

    logger.info(f"Incoming request: {request.method} {request.url.path}")

    response = await call_next(request)

    duration = time.time() - start_time

    logger.info(
        f"Response: {response.status_code} | "
        f"Duration: {duration:.4f} seconds"
    )

    return response


@app.get("/")
def home():
    return {"message": "Log Monitoring API is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}