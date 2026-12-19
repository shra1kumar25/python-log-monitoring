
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
# LOGIN SECURITY CONFIGURATION
# --------------------------------------------------

DEMO_USERNAME = os.getenv("DEMO_USERNAME", "admin")
DEMO_PASSWORD = os.getenv("DEMO_PASSWORD", "admin123")

# Username-based failed-login monitoring
FAILED_LOGIN_THRESHOLD = 3
FAILED_LOGIN_WINDOW = 300  # 5 minutes

failed_login_times = defaultdict(deque)

# IP-based rate limiting
IP_LOGIN_THRESHOLD = 5
IP_LOGIN_WINDOW = 300       # 5 minutes
IP_BLOCK_DURATION = 300     # 5 minutes

ip_failed_login_times = defaultdict(deque)
blocked_ips = {}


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
# AUTHENTICATION AND RATE LIMITING
# --------------------------------------------------

@app.post("/login")
def login(credentials: LoginRequest, request: Request):

    username = credentials.username

    client_ip = (
        request.client.host
        if request.client
        else "unknown"
    )

    current_time = time.time()

    # ----------------------------------------------
    # CHECK WHETHER IP IS BLOCKED
    # ----------------------------------------------

    blocked_until = blocked_ips.get(client_ip)

    if blocked_until is not None:

        if current_time < blocked_until:

            remaining_seconds = int(
                blocked_until - current_time
            ) + 1

            logger.warning(
                "Blocked login request | IP=%s | Remaining=%s seconds",
                client_ip,
                remaining_seconds
            )

            raise HTTPException(
                status_code=429,
                detail={
                    "message": "Too many failed login attempts",
                    "retry_after_seconds": remaining_seconds
                }
            )

        # Block duration has expired
        del blocked_ips[client_ip]

        ip_failed_login_times[client_ip].clear()

        logger.info(
            "IP login block expired | IP=%s",
            client_ip
        )

    # ----------------------------------------------
    # SUCCESSFUL LOGIN
    # ----------------------------------------------

    if (
        username == DEMO_USERNAME
        and credentials.password == DEMO_PASSWORD
    ):

        logger.info(
            "Successful login | username=%r | IP=%s",
            username,
            client_ip
        )

        failed_login_times[username].clear()

        return {
            "message": "Login successful",
            "username": username,
            "ip": client_ip
        }

    # ----------------------------------------------
    # USERNAME-BASED FAILED LOGIN DETECTION
    # ----------------------------------------------

    username_attempts = failed_login_times[username]

    while (
        username_attempts
        and current_time - username_attempts[0]
        > FAILED_LOGIN_WINDOW
    ):
        username_attempts.popleft()

    username_attempts.append(current_time)

    total_username_attempts = len(username_attempts)

    logger.warning(
        "Failed login | username=%r | IP=%s | "
        "Attempts in 5 minutes=%s",
        username,
        client_ip,
        total_username_attempts
    )

    if total_username_attempts >= FAILED_LOGIN_THRESHOLD:

        logger.critical(
            "SECURITY ALERT: Multiple failed logins within 5 minutes "
            "| username=%r | IP=%s | Attempts=%s",
            username,
            client_ip,
            total_username_attempts
        )

    # ----------------------------------------------
    # IP-BASED FAILED LOGIN TRACKING
    # ----------------------------------------------

    ip_attempts = ip_failed_login_times[client_ip]

    while (
        ip_attempts
        and current_time - ip_attempts[0] > IP_LOGIN_WINDOW
    ):
        ip_attempts.popleft()

    ip_attempts.append(current_time)

    total_ip_attempts = len(ip_attempts)

    logger.warning(
        "IP login failure count | IP=%s | Attempts in 5 minutes=%s",
        client_ip,
        total_ip_attempts
    )

    # ----------------------------------------------
    # AUTOMATIC IP BLOCKING
    # ----------------------------------------------

    if total_ip_attempts >= IP_LOGIN_THRESHOLD:

        blocked_ips[client_ip] = (
            current_time + IP_BLOCK_DURATION
        )

        logger.critical(
            "SECURITY ALERT: IP TEMPORARILY BLOCKED "
            "| IP=%s | Failed attempts=%s | Block duration=300 seconds",
            client_ip,
            total_ip_attempts
        )

    raise HTTPException(
        status_code=401,
        detail="Invalid username or password"
    )
