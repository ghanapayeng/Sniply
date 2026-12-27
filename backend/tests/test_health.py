from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from backend import app as application
from backend.app.config import TestingConfig


def test_health_probes_bypass_limits_but_report_database_failure(monkeypatch):
    # Exercise real rate limiting without touching shared counters or external services.
    limiter = Limiter(get_remote_address, default_limits=["1 per hour"], storage_uri="memory://")
    monkeypatch.setattr(application, "limiter", limiter)
    monkeypatch.setattr(TestingConfig, "RATELIMIT_ENABLED", True)
    monkeypatch.setattr(TestingConfig, "SQLALCHEMY_DATABASE_URI", "sqlite://")
    monkeypatch.setattr(TestingConfig, "SQLALCHEMY_ENGINE_OPTIONS", {})
    monkeypatch.setattr(application, "init_redis", lambda app: None)
    client = application.create_app("testing").test_client()

    assert client.get("/").status_code == 200
    assert client.get("/").status_code == 429
    for path in ("/health", "/api/v1/health"):
        for _ in range(3):
            assert client.get(path).status_code == 200

    def fail_query(statement):
        raise RuntimeError("database unavailable")

    monkeypatch.setattr(application.db.session, "execute", fail_query)
    response = client.get("/health")
    assert response.status_code == 503
    assert response.get_json()["database"] == "unhealthy"
