"""Integration tests for all TalentLens AI FastAPI REST endpoints."""

from __future__ import annotations

import io
import sys
from pathlib import Path

from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.main import app  # noqa: E402

client = TestClient(app)


def test_health_and_meta_endpoints() -> None:
    health = client.get("/api/v1/health")
    assert health.status_code == 200
    body = health.json()
    assert body["status"] == "ok"
    assert body["model_loaded"] is True
    assert body["database_ready"] is True
    assert body["roles_indexed"] == 10

    roles = client.get("/api/v1/roles")
    assert roles.status_code == 200
    assert len(roles.json()) == 10

    samples = client.get("/api/v1/samples")
    assert samples.status_code == 200
    assert len(samples.json()) >= 3

    model_info = client.get("/api/v1/model-info")
    assert model_info.status_code == 200
    assert "holdout_accuracy" in model_info.json()


def test_analyze_text_and_history_crud() -> None:
    payload = {
        "resume_text": (
            "Arjun Test\narjun@example.com | +91 98765 43210 | github.com/arjun\n"
            "Summary\nBackend Developer building scalable Python FastAPI microservices.\n"
            "Skills\nPython, FastAPI, PostgreSQL, SQL, Docker, Redis, REST APIs, Git, JWT\n"
            "Experience\n- Designed REST APIs handling 15,000+ daily requests with 99.9% uptime.\n"
            "- Cut p95 response time by 48% using Redis caching.\n"
            "Education\nMCA Computer Science"
        ),
        "job_description": "Seeking Backend Developer skilled in Python, FastAPI, PostgreSQL, Docker, AWS, and Redis.",
        "target_role": "Backend Developer",
    }

    resp = client.post("/api/v1/analyze", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["predicted_role"] == "Backend Developer"
    assert 0 <= data["ats_score"] <= 100
    assert data["jd_similarity_score"] is not None
    assert "AWS" in data["jd_missing_skills"]
    assert "FastAPI" in data["jd_matched_skills"]

    analysis_id = data["analysis_id"]

    # Verify history list and detail retrieval
    hist = client.get("/api/v1/history?limit=10")
    assert hist.status_code == 200
    assert any(item["id"] == analysis_id for item in hist.json())

    detail = client.get(f"/api/v1/history/{analysis_id}")
    assert detail.status_code == 200
    assert detail.json()["result"]["analysis_id"] == analysis_id

    # Verify delete cleanup (keeps test DB tidy)
    deleted = client.delete(f"/api/v1/history/{analysis_id}")
    assert deleted.status_code == 200

    missing = client.get(f"/api/v1/history/{analysis_id}")
    assert missing.status_code == 404


def test_analyze_invalid_input_validation() -> None:
    resp = client.post("/api/v1/analyze", json={"resume_text": "too short"})
    assert resp.status_code == 422


def test_analyze_file_txt_and_unsupported_extension() -> None:
    good_txt = (
        "Neha Test\nneha@example.com | +91 90000 11111\n"
        "Skills\nSQL, Excel, Python, Pandas, Power BI, Tableau, Statistics, Data Visualization\n"
        "Experience\n- Automated weekly KPI dashboards saving 10 hours weekly.\n"
        "Education\nB.Sc Data Science"
    )
    resp = client.post(
        "/api/v1/analyze-file",
        files={"file": ("neha_resume.txt", io.BytesIO(good_txt.encode("utf-8")), "text/plain")},
        data={"target_role": "Data Analyst"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["source_type"] == "txt"
    assert body["predicted_role"] == "Data Analyst"
    # Clean up test record
    client.delete(f"/api/v1/history/{body['analysis_id']}")

    bad = client.post(
        "/api/v1/analyze-file",
        files={"file": ("malware.exe", io.BytesIO(b"MZ123456"), "application/octet-stream")},
    )
    assert bad.status_code == 400


def test_stats_and_frontend_root() -> None:
    stats = client.get("/api/v1/stats")
    assert stats.status_code == 200
    assert stats.json()["roles_indexed"] == 10

    root = client.get("/")
    assert root.status_code == 200
    assert "TalentLens AI" in root.text
