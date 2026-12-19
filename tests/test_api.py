
import json

import pytest
from fastapi.testclient import TestClient

from app.main import (
    app,
    failed_login_times,
    ip_failed_login_times,
    blocked_ips,
    logger,
)

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_security_state():
    """Reset in-memory security data before every test."""
    failed_login_times.clear()
    ip_failed_login_times.clear()
    blocked_ips.clear()
    yield
    failed_login_times.clear()
    ip_failed_login_times.clear()
    blocked_ips.clear()


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == "Log Monitoring API is running"


def test_successful_login():
    response = client.post(
        "/login",
        json={"username": "admin", "password": "admin123"},
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Login successful"
    assert response.json()["username"] == "admin"


def test_failed_login():
    response = client.post(
        "/login",
        json={"username": "admin", "password": "wrong"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid username or password"


def test_repeated_failed_login_detection():
    for _ in range(3):
        response = client.post(
            "/login",
            json={"username": "admin", "password": "wrong"},
        )

    assert response.status_code == 401
    assert len(failed_login_times["admin"]) == 3


def test_ip_rate_limiting():
    for _ in range(5):
        response = client.post(
            "/login",
            json={"username": "admin", "password": "wrong"},
        )

        assert response.status_code == 401

    response = client.post(
        "/login",
        json={"username": "admin", "password": "wrong"},
    )

    assert response.status_code == 429
    assert response.json()["detail"]["message"] == (
        "Too many failed login attempts"
    )


def test_successful_login_resets_username_failures():
    for _ in range(2):
        client.post(
            "/login",
            json={"username": "admin", "password": "wrong"},
        )

    response = client.post(
        "/login",
        json={"username": "admin", "password": "admin123"},
    )

    assert response.status_code == 200
    assert len(failed_login_times["admin"]) == 0


def test_json_log_format():
    record = logger.makeRecord(
        "api",
        20,
        "test.py",
        1,
        "Test structured log",
        (),
        None,
        extra={
            "event": "test_event",
            "method": "GET",
            "path": "/health",
            "status_code": 200,
        },
    )

    formatted = logger.handlers[0].formatter.format(record)
    log_data = json.loads(formatted)

    assert log_data["level"] == "INFO"
    assert log_data["message"] == "Test structured log"
    assert log_data["event"] == "test_event"
    assert log_data["status_code"] == 200
