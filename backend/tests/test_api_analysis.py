"""Tests for analysis API endpoints."""

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_overview_endpoint():
    response = client.get("/api/v1/analysis/overview")
    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert "data" in data
    assert "total_jobs" in data["data"]


def test_city_salary_endpoint():
    response = client.get("/api/v1/analysis/city-salary?limit=5")
    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert "cities" in data["data"]


def test_exp_salary_endpoint():
    response = client.get("/api/v1/analysis/exp-salary")
    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 200
    assert "exp_levels" in data["data"]
