
import logging
import os
import time
from collections import defaultdict, deque
from logging.handlers import RotatingFileHandler

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel


# --------------------------------------------------
# LOGGING CONFIGURATION
# --------------------------------------------------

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


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(title="Log Monitoring API")


# --------------------------------------------------
# DEMO LOGIN CONFIGURATION
# --------------------------------------------------

DEMO_USERNAME = os.getenv("DEMO_USERNAME", "admin")
DEMO_PASSWORD = os.getenv("DEMO_PASSWORD", "admin123")

FAILED_LOGIN_THRESHOLD = 3
FAILED_LOGIN_WINDOW = 300  # 5 minutes

failed_login_times = defaultdict(deque)


class LoginRequest(BaseModel):
    username: str
    password: str


# --------------------------------------------------
# REQUEST LOGGING MIDDLEWARE
# --------------------------------------------------

@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()

    logger.info(
        "Incoming request: %s %s",
        request.method,
        request.url.path
    )

    try:
        response = await call_next(request)

        duration = time.time() - start_time

        logger.info(
            "Response: %s | Duration: %.4f seconds",
            response.status_code,
            duration
        )

        return response

    except Exception:
        duration = time.time() - start_time

        logger.exception(
            "Unhandled exception: %s %s | Duration: %.4f seconds",
            request.method,
            request.url.path,
            duration
        )

        raise


# --------------------------------------------------
# HOME ENDPOINT
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Log Monitoring API is running"
    }


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# --------------------------------------------------
# AUTHENTICATION EVENT LOGGING
# --------------------------------------------------

@app.post("/login")
def login(credentials: LoginRequest, request: Request):

    username = credentials.username

    client_ip = (
        request.client.host
        if request.client
        else "unknown"
    )

    # Successful login
    if (
        username == DEMO_USERNAME
        and credentials.password == DEMO_PASSWORD
    ):
        logger.info(
            "Successful login | username=%r | IP=%s",
            username,
            client_ip
        )

        # Reset failed attempts after successful login
        failed_login_times[username].clear()

        return {
            "message": "Login successful",
            "username": username,
            "ip": client_ip
        }

    # Failed login tracking
    current_time = time.time()

    attempts = failed_login_times[username]

    # Remove attempts older than five minutes
    while (
        attempts
        and current_time - attempts[0] > FAILED_LOGIN_WINDOW
    ):
        attempts.popleft()

    # Record current failed attempt
    attempts.append(current_time)

    total_attempts = len(attempts)

    logger.warning(
        "Failed login | username=%r | IP=%s | Attempts in 5 minutes=%s",
        username,
        client_ip,
        total_attempts
    )

    # Generate security alert
    if total_attempts >= FAILED_LOGIN_THRESHOLD:
        logger.critical(
            "SECURITY ALERT: Multiple failed logins within 5 minutes "
            "| username=%r | IP=%s | Attempts=%s",
            username,
            client_ip,
            total_attempts
        )

    raise HTTPException(
        status_code=401,
        detail="Invalid username or password"
    )
