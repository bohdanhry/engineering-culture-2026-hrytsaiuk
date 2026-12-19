import logging
import subprocess
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


@pytest.fixture
def app_caplog(caplog):
    """Підключає caplog.handler до логера 'app' (у якого propagate=False)."""
    logger = logging.getLogger("app")
    previous_level = logger.level
    logger.setLevel(logging.INFO)
    logger.addHandler(caplog.handler)
    try:
        yield caplog
    finally:
        logger.removeHandler(caplog.handler)
        logger.setLevel(previous_level)


def _request_records(caplog):
    return [r for r in caplog.records if r.getMessage() == "request"]


def test_request_log_warning_on_404(app_caplog):
    response = client.get("/items/999999")
    assert response.status_code == 404

    records = _request_records(app_caplog)
    assert records
    record = records[-1]
    assert record.levelno == logging.WARNING

    fields = getattr(record, "fields", {})
    for key in ("method", "path", "status", "request_id", "duration_ms"):
        assert key in fields
    assert fields["method"] == "GET"
    assert fields["path"] == "/items/999999"
    assert fields["status"] == 404


def test_request_log_info_on_health(app_caplog):
    response = client.get("/health")
    assert response.status_code == 200

    records = _request_records(app_caplog)
    assert records
    record = records[-1]
    assert record.levelno == logging.INFO
    assert record.fields["status"] == 200


def test_distinct_request_ids_for_consecutive_requests(app_caplog):
    first = client.get("/health")
    second = client.get("/health")

    first_id = first.headers["X-Request-ID"]
    second_id = second.headers["X-Request-ID"]

    assert first_id
    assert second_id
    assert first_id != second_id

    request_ids = [r.fields["request_id"] for r in _request_records(app_caplog)[-2:]]
    assert len(set(request_ids)) == 2


def test_response_header_matches_log_request_id(app_caplog):
    response = client.get("/health")
    header_id = response.headers["X-Request-ID"]

    record = _request_records(app_caplog)[-1]
    assert record.fields["request_id"] == header_id


def test_metrics_counters_increment_on_404():
    before = client.get("/metrics").json()
    before_total = before["requests_total"]
    before_404 = before["status_codes"].get("404", 0)

    response = client.get("/items/999999")
    assert response.status_code == 404

    after = client.get("/metrics").json()
    assert after["requests_total"] - before_total >= 2
    assert after["status_codes"].get("404", 0) == before_404 + 1


def test_unhandled_exception_logged_and_counted_as_500(app_caplog):
    path = "/_test_boom"

    def boom():
        raise RuntimeError("boom")

    app.add_api_route(path, boom, methods=["GET"])
    error_client = TestClient(app, raise_server_exceptions=False)

    before = error_client.get("/metrics").json()
    before_errors = before["errors_total"]

    try:
        response = error_client.get(path)
    finally:
        app.router.routes[:] = [
            route for route in app.router.routes if getattr(route, "path", None) != path
        ]

    assert response.status_code == 500

    records = [
        r for r in _request_records(app_caplog) if getattr(r, "fields", {}).get("path") == path
    ]
    assert records
    record = records[-1]
    assert record.levelno == logging.ERROR
    assert record.fields["status"] == 500
    assert record.fields["error"] == "RuntimeError"

    after = error_client.get("/metrics").json()
    assert after["errors_total"] == before_errors + 1


def test_healthcheck_cli_errors():
    script_path = str(Path(__file__).resolve().parents[1] / "tools" / "healthcheck.py")

    failed = subprocess.run(
        [sys.executable, script_path, "http://127.0.0.1:9"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert failed.returncode != 0

    missing_args = subprocess.run(
        [sys.executable, script_path],
        capture_output=True,
        text=True,
        check=False,
    )
    assert missing_args.returncode == 2
