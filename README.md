# Python Log Monitoring & Security Dashboard

## 1. Project Overview

**Project Name:** Python Log Monitoring & Security Dashboard

**GitHub Repository:** https://github.com/shra1kumar25/python-log-monitoring

This project implements a Python-based logging and security monitoring system using Python and FastAPI.

It captures application activities, records errors, monitors authentication attempts, detects suspicious login behavior, applies IP-based rate limiting, stores structured JSON logs, and provides a real-time dashboard to monitor security events.

The main objective is to understand how logging, monitoring, exception handling, and basic security mechanisms work in a backend application.

---

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.14 | Core programming language |
| FastAPI | Backend REST API framework |
| Uvicorn | ASGI server |
| Logging | Application and security logging |
| RotatingFileHandler | Automatic log file rotation |
| JSON | Structured log storage |
| Pydantic | Request data validation |
| Pytest | Automated testing |
| HTTPX | API testing |
| HTML | Dashboard structure |
| CSS | Dashboard styling |
| JavaScript | Dynamic dashboard updates |
| Git & GitHub | Version control and source code management |
| WSL Ubuntu | Development environment |
| VS Code | Code editor |
| Swagger UI | API documentation and testing |

---

## 3. Project Structure

```text
python-log-monitoring/
│
├── app/
│   ├── main.py
│   └── dashboard.html
│
├── tests/
│   └── test_api.py
│
├── 01_logging_basics.py
├── 02_log_rotation.py
├── requirements.txt
├── .gitignore
└── README.md
```

**Important files:**

- `01_logging_basics.py` – Python logging fundamentals and exception logging.
- `02_log_rotation.py` – Implements rotating log files.
- `app/main.py` – FastAPI application, logging middleware, authentication monitoring, security detection and monitoring endpoints.
- `app/dashboard.html` – Real-time security monitoring dashboard.
- `tests/test_api.py` – Automated API and security tests.
- `requirements.txt` – Project dependencies.
- `.gitignore` – Excludes virtual environments, cache files and log files from Git.

---

## 4. Python Logging Fundamentals

Implemented Python's built-in logging module to record application activities.

### Logging Levels

| Level | Purpose |
|---|---|
| DEBUG | Detailed debugging information |
| INFO | Normal application activities |
| WARNING | Unexpected or suspicious situations |
| ERROR | Application errors |
| CRITICAL | Serious security or application issues |

### Concepts Implemented

- `logging.basicConfig()`
- `logging.getLogger()`
- `logging.Formatter()`
- `logging.FileHandler()`
- `logging.StreamHandler()`
- Logging levels and timestamps.
- Logging messages into files.
- Reading and monitoring log files.

### Example

```python
import logging

logging.basicConfig(
    filename="app.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logging.info("Application started")
logging.warning("Suspicious activity detected")
logging.error("Application error occurred")
```

**Expected output:**

```text
2026-12-19 10:30:00 - INFO - Application started
2026-12-19 10:30:05 - WARNING - Suspicious activity detected
2026-12-19 10:30:10 - ERROR - Application error occurred
```

---

## 5. Log File Monitoring

Practiced Linux commands to inspect and monitor application log files.

| Command | Purpose |
|---|---|
| `cat app.log` | Display complete log file |
| `tail app.log` | Display latest log entries |
| `tail -f app.log` | Monitor logs continuously |
| `grep ERROR app.log` | Find error messages |
| `grep WARNING app.log` | Find warning messages |
| `grep -E "ERROR\|WARNING" app.log` | Search multiple log levels |

**Concepts learned:**

- Log inspection
- Real-time log monitoring
- Searching log patterns
- Identifying application errors
- Troubleshooting using logs

---

## 6. Exception Logging

Implemented exception handling with logging.

**Concepts:**

- `try`
- `except`
- `finally`
- `logging.exception()`
- Exception traceback
- Error tracking

Example:

```python
import logging

try:
    result = 10 / 0

except ZeroDivisionError:
    logging.exception("Division error occurred")
```

**Output:** The error message and traceback are recorded in the log file.

This helps developers identify where and why an application failure occurred.

---

## 7. Log Rotation

Implemented automatic log rotation using Python's `RotatingFileHandler`.

**Why log rotation?**

Application log files can grow continuously and consume disk space. Log rotation prevents one log file from growing indefinitely.

### Configuration

```python
from logging.handlers import RotatingFileHandler

handler = RotatingFileHandler(
    "application.log",
    maxBytes=1024,
    backupCount=3
)
```

**Implementation:**

- Maximum log file size: 1 KB for practice.
- Backup files maintained: 3.
- Automatically creates backup files when the current file reaches its configured size.

**Output:**

```text
application.log
application.log.1
application.log.2
application.log.3
```

---

## 8. FastAPI Logging Application

Created a REST API using FastAPI.

**Server command:**

```bash
uvicorn app.main:app --reload --port 8001
```

Port 8001 was used because port 8000 was already occupied.

### API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Application welcome message |
| GET | `/health` | Health check |
| POST | `/login` | Authentication testing |
| GET | `/dashboard` | Security monitoring dashboard |
| GET | `/api/monitoring/summary` | Security monitoring statistics |
| GET | `/api/monitoring/events` | Recent security events |

### API Outputs

**GET /**

```json
{
  "message": "Log Monitoring API is running"
}
```

**GET /health**

```json
{
  "status": "healthy"
}
```

Swagger documentation:

```text
http://127.0.0.1:8001/docs
```

---

## 9. Request Logging Middleware

Implemented FastAPI middleware to monitor incoming HTTP requests.

The middleware records:

- HTTP method
- Request URL/path
- Response status code
- Request processing duration
- Application exceptions

**Example log information:**

```text
INFO - Incoming request: GET /health
INFO - Response status: 200
INFO - Request duration: 0.002 seconds
```

**Concepts learned:**

- FastAPI middleware
- HTTP request lifecycle
- Request and response monitoring
- Execution time measurement
- Exception logging

---

## 10. Authentication Monitoring

Implemented a demo login endpoint with username and password validation.

Demo credentials:

```text
Username: admin
Password: admin123
```

### Successful Login

- Validates the username and password.
- Records successful login activity.
- Generates an INFO-level log.
- Updates successful login statistics.

### Failed Login

- Rejects invalid credentials with HTTP 401.
- Records failed login activity.
- Generates a WARNING-level log.
- Updates failed login statistics.

**Failed login response:**

```json
{
  "detail": "Invalid username or password"
}
```

**Concepts learned:**

- Authentication validation
- HTTP status codes
- Login activity monitoring
- INFO and WARNING logging
- Security event recording

Note: This is a demonstration login mechanism, not production-grade authentication.

---

## 11. Repeated Failed Login Detection

Implemented monitoring for repeated failed login attempts.

**Configuration:**

- Maximum attempts before alert: 3.
- Monitoring time window: 5 minutes (300 seconds).

### Process

1. User attempts to log in.
2. Invalid credentials generate a failed login event.
3. Failed attempts are tracked by username.
4. When the threshold is reached, a CRITICAL security alert is generated.
5. Successful login resets the username's failed-attempt counter.

**Security alert example:**

```text
CRITICAL - Repeated failed login attempts detected
```

**Concepts learned:**

- `defaultdict`
- `deque`
- Time-window-based detection
- Failed login tracking
- Threshold-based alerting

---

## 12. IP-Based Login Monitoring

Extended security monitoring to track failed login attempts by IP address.

**Implementation:**

- Captures the client's IP address.
- Associates failed login attempts with the IP.
- Tracks suspicious IP activity.
- Records IP-related security events.

This helps identify repeated login failures originating from the same IP address.

---

## 13. IP-Based Rate Limiting

Implemented temporary IP blocking after repeated failed login attempts.

**Configuration:**

| Setting | Value |
|---|---|
| Failed attempts threshold | 5 |
| Monitoring window | 5 minutes |
| IP block duration | 5 minutes |
| Blocked response | HTTP 429 |

### Process

1. Client sends login requests.
2. Failed attempts are tracked by IP.
3. After five failures, the IP is temporarily blocked.
4. Further login attempts from that IP receive HTTP 429.
5. The response includes retry-after information.
6. Once the block expires, the IP can attempt login again.

**Concepts learned:**

- Rate limiting
- IP-based security monitoring
- Time-based blocking
- HTTP 429 Too Many Requests
- Retry-after handling

---

## 14. Structured JSON Logging

Enhanced the logging system to generate structured JSON logs instead of plain text logs.

Implemented a custom `JSONFormatter`.

### Captured Fields

- Timestamp
- Log level
- Logger name
- Message
- Event type
- Username
- IP address
- HTTP method
- Request path
- Status code
- Request duration
- Failed attempts
- Retry-after duration
- Block duration
- Exception information when available

**Example JSON log:**

```json
{
  "timestamp": "2026-12-19T12:44:04.861313+00:00",
  "level": "WARNING",
  "logger": "api",
  "message": "Failed login attempt",
  "event": "login_failed",
  "username": "admin",
  "ip": "127.0.0.1",
  "attempts": 1
}
```

**Validation command:**

```bash
tail -1 api.log | python -m json.tool
```

**Benefits:**

- Machine-readable logs
- Easier log searching and filtering
- Better integration with monitoring platforms
- Easier security event analysis
- Consistent logging structure

---

## 15. Real-Time Security Monitoring Dashboard

Created a browser-based dashboard using HTML, CSS and JavaScript, integrated with FastAPI.

**Dashboard URL:**

```text
http://127.0.0.1:8001/dashboard
```

### Dashboard Metrics

1. Successful Logins
2. Failed Logins
3. Security Alerts
4. Blocked Requests
5. Active Blocked IPs

### Active IP Blocks Table

Displays currently blocked IP addresses and their remaining block duration.

### Recent Security Events Table

Displays:

- Event timestamp
- Event type
- Username
- IP address
- Security level
- Failed attempt count

### Real-Time Updates

JavaScript periodically calls:

```text
/api/monitoring/summary
/api/monitoring/events
```

The dashboard refreshes automatically every 3 seconds using JavaScript `setInterval()`.

### Dashboard Concepts

- HTML structure
- CSS styling
- JavaScript DOM manipulation
- Fetch API
- REST API integration
- JSON response handling
- Automatic polling
- Real-time metric updates

### Verified Outputs

**Failed login tracking:**

- Generated an invalid login request.
- Failed Logins counter increased to 2.
- Confirmed that the dashboard updated automatically.

**Successful login tracking:**

- Generated a valid login request.
- Successful Logins counter increased to 1.

The dashboard successfully demonstrated live tracking of both successful and failed login activity.

---

## 16. Automated API Testing

Implemented automated tests using Pytest and HTTPX.

**Test file:**

```text
tests/test_api.py
```

### Eight Implemented Tests

| Test | Purpose |
|---|---|
| 1 | Verify health endpoint |
| 2 | Verify home endpoint |
| 3 | Verify successful login |
| 4 | Verify failed login |
| 5 | Verify repeated failed login detection |
| 6 | Verify IP rate limiting |
| 7 | Verify successful login resets failed attempts |
| 8 | Verify JSON log format |

### Run Tests

```bash
python -m pytest -v
```

### Test Result

```text
8 passed
```

All eight automated tests passed.

One Starlette deprecation warning was displayed regarding the HTTPX-based test client. It did not cause any test failures.

**Concepts learned:**

- Unit testing
- API testing
- Test client
- Assertions
- HTTP response validation
- Security behavior testing
- Automated regression testing

---

## 17. Dependencies

The project dependencies are maintained in:

```text
requirements.txt
```

Main dependencies include:

```text
fastapi
uvicorn
pydantic
pytest
httpx
```

Install dependencies using:

```bash
pip install -r requirements.txt
```

---

## 18. Git and GitHub Version Control

The project is maintained in GitHub.

**Repository:**

https://github.com/shra1kumar25/python-log-monitoring

### Implemented Git Practices

- Repository initialization.
- GitHub remote configuration.
- Creating commits for individual implementations.
- Pushing changes to the main branch.
- Maintaining `.gitignore`.
- Excluding virtual environments and generated log files.

### Major Commit History

| Commit | Implementation |
|---|---|
| `4ab95a1` | Python logging basics and file logging |
| `d0eecdc` | Exception logging and log rotation |
| `955d5ed` | FastAPI request logging middleware |
| `4873f0a` | Exception logging and API log rotation |
| `8c0b3b4` | Repeated failed login detection |
| `10d2967` | IP-based login monitoring |
| `c78356a` | Time-window-based failed login detection |
| `eae1294` | IP-based login rate limiting |
| `b45c664` | Structured JSON logging |
| `4d821a6` | Automated API security tests |

The real-time dashboard implementation is the current uncommitted work and should be committed after final validation.

---

## 19. End-to-End Application Workflow

```text
Client Request
      |
      v
FastAPI Application
      |
      v
Request Logging Middleware
      |
      v
Authentication / API Processing
      |
      v
Security Monitoring
      |
      +----------------------+
      |                      |
      v                      v
Successful Login       Failed Login
      |                      |
      v                      v
INFO Log               WARNING Log
      |                      |
      |                Failed Attempt Tracking
      |                      |
      |                Threshold Detection
      |                      |
      |                IP Rate Limiting
      |                      |
      +----------+-----------+
                 |
                 v
        Security Event Recording
                 |
                 v
         Structured JSON Logs
                 |
                 v
       Monitoring API Endpoints
                 |
                 v
       Real-Time Dashboard
                 |
                 v
       Security Metrics & Events
```

---

## 20. Important Concepts Learned

### Python

- Logging module
- Logging levels
- Custom log formatting
- File handling
- Exception handling
- Tracebacks
- RotatingFileHandler
- `defaultdict`
- `deque`
- Time-based tracking
- JSON serialization

### Backend Development

- FastAPI
- REST API development
- Middleware
- HTTP methods
- HTTP status codes
- Request and response handling
- Pydantic validation
- Uvicorn server

### Security

- Authentication monitoring
- Failed login detection
- IP-based monitoring
- Rate limiting
- Temporary IP blocking
- Security alerts
- Event tracking
- Structured security logs

### Frontend

- HTML
- CSS
- JavaScript
- Fetch API
- DOM manipulation
- Automatic dashboard refresh
- Backend and frontend integration

### Testing and DevOps

- Pytest
- HTTPX
- Automated API testing
- Git
- GitHub
- Linux terminal commands
- Environment management

---

## 21. Current Project Status

| Component | Status |
|---|---|
| Python logging fundamentals | Completed |
| File-based logging | Completed |
| Exception logging | Completed |
| Log rotation | Completed |
| FastAPI application | Completed |
| Request logging middleware | Completed |
| Authentication monitoring | Implemented |
| Repeated failed login detection | Implemented |
| IP-based monitoring | Implemented |
| Time-window detection | Implemented |
| IP-based rate limiting | Implemented |
| Structured JSON logging | Completed |
| Automated API tests | Completed – 8 passed |
| Real-time security dashboard | Implemented and basic live updates verified |
| Dashboard security/access control | Not yet implemented |
| Dashboard Git commit and push | Pending |

---

## 22. Production Improvements to Consider

The current project is a practical learning implementation. Before production use, consider:

1. Protect the dashboard and monitoring API endpoints with authentication and authorization.
2. Replace demo login credentials with secure password hashing and proper authentication.
3. Move in-memory security counters and events to Redis or a persistent database.
4. Use shared state when running multiple Uvicorn workers.
5. Configure trusted proxy handling before relying on forwarded client IP headers.
6. Add dashboard tests and more security test cases.
7. Add log retention, monitoring alerts and centralized log management.
8. Protect sensitive information from being written into logs.

**Important limitation:** Security counters, IP blocks, and dashboard event history are currently stored in memory. They reset when the application restarts and are not shared between multiple worker processes.

---

## 23. Project Summary

Developed a Python-based Log Monitoring and Security Dashboard using FastAPI, implementing structured JSON logging, exception tracking, rotating log files, authentication monitoring, repeated failed login detection, IP-based rate limiting, and automated API testing.

Integrated a real-time dashboard using HTML, CSS and JavaScript to monitor successful logins, failed logins, security alerts, blocked requests, active IP blocks, and recent security events.

**Testing:** 8 automated tests passed.

**Repository:** https://github.com/shra1kumar25/python-log-monitoring
