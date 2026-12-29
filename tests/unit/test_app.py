import json
import logging
from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

from server.config import DatabaseSettings, Environment, Settings
from server.logging import JsonFormatter
from server.main import create_app


class Login(BaseModel):
    password: int


def add_test_routes(app: FastAPI) -> None:
    @app.get("/api/test/boom")
    def boom() -> None:
        raise RuntimeError("secret detail")

    @app.post("/api/test/login")
    def login(_body: Login) -> None: ...

    # The catch-all route must stay last.
    routes = app.router.routes
    routes[-3:] = [*routes[-2:], routes[-3]]


@pytest.fixture
def client(settings: Settings, unreachable_database: DatabaseSettings) -> Iterator[TestClient]:
    app = create_app(settings, unreachable_database)
    add_test_routes(app)
    with TestClient(app) as test_client:
        yield test_client


def test_live_does_not_need_the_database(client: TestClient) -> None:
    response = client.get("/api/health/live")
    assert (response.status_code, response.json()) == (200, {"status": "ok"})


def test_ready_fails_without_the_database(client: TestClient) -> None:
    response = client.get("/api/health/ready")
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "unavailable"


@pytest.mark.parametrize("path", ["/", "/api/health/live", "/api/nope", "/api/test/boom"])
def test_sec_01_headers_are_on_every_response(client: TestClient, path: str) -> None:
    headers = client.get(path).headers
    policy = headers["content-security-policy"]
    assert "default-src 'self'" in policy
    assert "frame-ancestors 'none'" in policy
    assert "unsafe" not in policy
    assert headers["x-content-type-options"] == "nosniff"
    assert headers["referrer-policy"] == "same-origin"
    assert "max-age=" in headers["strict-transport-security"]


def test_hsts_is_only_sent_in_production(
    settings: Settings, unreachable_database: DatabaseSettings
) -> None:
    development = settings.model_copy(update={"environment": Environment.DEVELOPMENT})
    response = TestClient(create_app(development, unreachable_database)).get("/")
    assert "strict-transport-security" not in response.headers


@pytest.mark.parametrize(
    ("environment", "status"),
    [(Environment.DEVELOPMENT, 200), (Environment.STAGING, 404), (Environment.PRODUCTION, 404)],
)
def test_code_05_docs_are_for_development_only(
    settings: Settings,
    unreachable_database: DatabaseSettings,
    environment: Environment,
    status: int,
) -> None:
    app = create_app(settings.model_copy(update={"environment": environment}), unreachable_database)
    client = TestClient(app)
    assert client.get("/api/docs").status_code == status
    assert client.get("/api/openapi.json").status_code == status


def test_unexpected_errors_hide_details_and_are_logged(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.INFO):
        response = client.get("/api/test/boom")
    assert response.status_code == 500
    assert response.json()["error"]["code"] == "internal_error"
    assert "secret detail" not in response.text
    assert "secret detail" in caplog.text


def test_invalid_input_is_not_echoed_back(client: TestClient) -> None:
    response = client.post("/api/test/login", json={"password": "hunter2"})
    assert response.status_code == 422
    assert "hunter2" not in response.text


def test_mon_01_request_log(client: TestClient, caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.INFO):
        response = client.get("/api/nope?token=hidden", headers={"Cookie": "session=hidden"})
    record = next(r for r in caplog.records if r.name == "server.request")
    entry = json.loads(JsonFormatter().format(record))
    assert entry["request_id"] == response.headers["x-request-id"]
    assert (entry["method"], entry["path"], entry["status"]) == ("GET", "/api/nope", 404)
    assert entry["duration_ms"] >= 0
    assert "hidden" not in json.dumps(entry)


def test_sec_02_large_bodies_are_rejected(client: TestClient) -> None:
    assert client.post("/api/test/login", content=b"x" * (64 * 1024 + 1)).status_code == 413
    assert client.post("/api/test/login", content=b"x" * (64 * 1024)).status_code == 422


def test_sec_02_large_chunked_bodies_are_rejected(client: TestClient) -> None:
    chunks = (b"x" * 1024 for _ in range(65))
    response = client.post(
        "/api/test/login", content=chunks, headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 413


def test_pages_are_handled_by_the_web_app(client: TestClient) -> None:
    response = client.get("/grammar")
    assert (response.status_code, response.text) == (200, "<html>app</html>")
    assert response.headers["cache-control"] == "no-cache"


def test_assets_are_cached(client: TestClient) -> None:
    assert "immutable" in client.get("/assets/app-abc123.js").headers["cache-control"]


@pytest.mark.parametrize(
    "path",
    [
        "/missing.js",
        "/api",
        "/api/nope",
        "/..%2Fsecret.txt",
        "/%2e%2e/secret.txt",
        "/..%5Csecret.txt",
        "/%00.js",
    ],
)
def test_missing_and_outside_files_are_404(client: TestClient, path: str) -> None:
    response = client.get(path)
    assert response.status_code == 404
    assert "error" in response.json()


def test_wrong_method_uses_the_error_format(client: TestClient) -> None:
    response = client.post("/api/health/live")
    assert response.status_code == 405
    assert response.json()["error"]["code"] == "method_not_allowed"
