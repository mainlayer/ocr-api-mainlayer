import os
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("MAINLAYER_API_KEY", "test-key")
os.environ.setdefault("MAINLAYER_RESOURCE_ID", "test-resource")


def _make_app():
    with patch("mainlayer.MainlayerClient"):
        from src.main import app
        return app


@pytest.fixture()
def authorized_client():
    app = _make_app()
    access_mock = MagicMock()
    access_mock.authorized = True
    with patch("src.main.ml") as ml_mock:
        ml_mock.resources.verify_access = AsyncMock(return_value=access_mock)
        with TestClient(app) as client:
            yield client, ml_mock


@pytest.fixture()
def unauthorized_client():
    app = _make_app()
    access_mock = MagicMock()
    access_mock.authorized = False
    with patch("src.main.ml") as ml_mock:
        ml_mock.resources.verify_access = AsyncMock(return_value=access_mock)
        with TestClient(app) as client:
            yield client, ml_mock


def test_health():
    app = _make_app()
    with TestClient(app) as client:
        resp = client.get("/health")
    assert resp.status_code == 200


def test_extract_authorized(authorized_client):
    client, _ = authorized_client
    resp = client.post(
        "/ocr/extract",
        files={"file": ("doc.pdf", b"%PDF-1.4 sample content", "application/pdf")},
        headers={"x-mainlayer-token": "valid-token"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "text" in data
    assert data["page_count"] >= 1
    assert data["credits_used"] >= 1


def test_extract_unauthorized(unauthorized_client):
    client, _ = unauthorized_client
    resp = client.post(
        "/ocr/extract",
        files={"file": ("doc.pdf", b"%PDF-1.4 sample", "application/pdf")},
        headers={"x-mainlayer-token": "bad-token"},
    )
    assert resp.status_code == 402


def test_extract_missing_token():
    app = _make_app()
    with TestClient(app) as client:
        resp = client.post(
            "/ocr/extract",
            files={"file": ("doc.pdf", b"%PDF-1.4 sample", "application/pdf")},
        )
    assert resp.status_code == 422


def test_extract_unsupported_type(authorized_client):
    client, _ = authorized_client
    resp = client.post(
        "/ocr/extract",
        files={"file": ("doc.gif", b"GIF89a", "image/gif")},
        headers={"x-mainlayer-token": "valid-token"},
    )
    assert resp.status_code == 415


def test_calculate_credits():
    from src.billing import calculate_credits
    assert calculate_credits(1) == 1.0
    assert calculate_credits(5) == 5.0
    assert calculate_credits(3, price_per_page=2.0) == 6.0
