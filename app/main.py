
import json
import logging
import os
import time
from collections import defaultdict, deque
from datetime import datetime, timezone
from logging.handlers import RotatingFileHandler

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel


# --------------------------------------------------
# STRUCTURED JSON LOG FORMATTER
# --------------------------------------------------

class JSONFormatter(logging.Formatter):

    def format(self, record):

        log_data = {
            "timestamp": datetime.fromtimestamp(
                record.created,
                tz=timezone.utc
            ).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage()
        }

        # Include additional structured fields
        extra_fields = [
            "event",
            "username",
            "ip",
            "method",
            "path",
            "status_code",
            "duration",
            "attempts",
            "retry_after_seconds",
            "block_duration"
        ]

        for field in extra_fields:
            if hasattr(record, field):
                log_data[field] = getattr(record, field)

        if record.exc_info:
            log_data["exception"] = self.formatException(
                record.exc_info
            )

        return json.dumps(log_data)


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

    handler.setFormatter(JSONFormatter())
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

# Username-based failed-login detection
FAILED_LOGIN_THRESHOLD = 3
FAILED_LOGIN_WINDOW = 300

failed_login_times = defaultdict(deque)

# IP-based rate limiting
IP_LOGIN_THRESHOLD = 5
IP_LOGIN_WINDOW = 300
IP_BLOCK_DURATION = 300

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
        "Incoming request",
        extra={
            "event": "request_received",
            "method": request.method,
            "path": request.url.path
        }
    )

    try:

        response = await call_next(request)

        duration = time.time() - start_time

        logger.info(
            "Request completed",
            extra={
                "event": "request_completed",
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration": round(duration, 4)
            }
        )

        return response

    except Exception:

        duration = time.time() - start_time

        logger.exception(
            "Unhandled request exception",
            extra={
                "event": "request_exception",
                "method": request.method,
                "path": request.url.path,
                "duration": round(duration, 4)
            }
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
                "Blocked login request",
                extra={
                    "event": "login_blocked",
                    "ip": client_ip,
                    "retry_after_seconds": remaining_seconds
                }
            )

            raise HTTPException(
                status_code=429,
                detail={
                    "message": "Too many failed login attempts",
                    "retry_after_seconds": remaining_seconds
                }
            )

        # Block duration expired
        del blocked_ips[client_ip]
        ip_failed_login_times[client_ip].clear()

        logger.info(
            "IP login block expired",
            extra={
                "event": "ip_block_expired",
                "ip": client_ip
            }
        )

    # ----------------------------------------------
    # SUCCESSFUL LOGIN
    # ----------------------------------------------

    if (
        username == DEMO_USERNAME
        and credentials.password == DEMO_PASSWORD
    ):

        logger.info(
            "Successful login",
            extra={
                "event": "login_success",
                "username": username,
                "ip": client_ip
            }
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
        "Failed login attempt",
        extra={
            "event": "login_failed",
            "username": username,
            "ip": client_ip,
            "attempts": total_username_attempts
        }
    )

    if total_username_attempts >= FAILED_LOGIN_THRESHOLD:

        logger.critical(
            "Multiple failed logins within 5 minutes",
            extra={
                "event": "repeated_login_alert",
                "username": username,
                "ip": client_ip,
                "attempts": total_username_attempts
            }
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
        "IP login failure count",
        extra={
            "event": "ip_login_failure_count",
            "ip": client_ip,
            "attempts": total_ip_attempts
        }
    )

    # ----------------------------------------------
    # AUTOMATIC IP BLOCKING
    # ----------------------------------------------

    if total_ip_attempts >= IP_LOGIN_THRESHOLD:

        blocked_ips[client_ip] = (
            current_time + IP_BLOCK_DURATION
        )

        logger.critical(
            "IP temporarily blocked",
            extra={
                "event": "ip_temporarily_blocked",
                "ip": client_ip,
                "attempts": total_ip_attempts,
                "block_duration": IP_BLOCK_DURATION
            }
        )

    raise HTTPException(
        status_code=401,
        detail="Invalid username or password"
    )
