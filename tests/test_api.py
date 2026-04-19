import os
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///./test_abiturient.sqlite3"

from fastapi.testclient import TestClient

from app.database import SessionLocal, create_all_tables, drop_all_tables
from app.main import app
from app.seed import seed_all


client = TestClient(app)


def setup_module():
    db_file = Path("test_abiturient.sqlite3")
    if db_file.exists():
        db_file.unlink()
    create_all_tables()
    with SessionLocal() as db:
        seed_all(db)


def teardown_module():
    drop_all_tables()
    db_file = Path("test_abiturient.sqlite3")
    if db_file.exists():
        db_file.unlink()


def test_programs_available():
    response = client.get("/api/programs")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 3


def test_create_applicant_document_application_and_status_change():
    applicant_payload = {
        "full_name": "Смирнов Андрей Игоревич",
        "phone": "+7-900-000-00-04",
        "email": "smirnov.ai@example.com",
    }
    applicant_response = client.post("/api/applicants", json=applicant_payload)
    assert applicant_response.status_code == 201
    applicant_id = applicant_response.json()["id"]

    document_payload = {
        "doc_type": "Паспорт",
        "doc_number": "4500 123123",
        "issued_by": "ОВД г. Тулы",
        "issue_date": "2021-06-15",
    }
    doc_response = client.post(f"/api/applicants/{applicant_id}/documents", json=document_payload)
    assert doc_response.status_code == 201

    programs = client.get("/api/programs").json()
    target_program_id = programs[0]["id"]

    application_response = client.post(
        "/api/applications",
        json={"applicant_id": applicant_id, "program_id": target_program_id},
    )
    assert application_response.status_code == 201
    application_id = application_response.json()["id"]

    status_response = client.patch(
        f"/api/applications/{application_id}/status",
        json={"status": "на проверке"},
    )
    assert status_response.status_code == 200
    assert status_response.json()["status"] == "на проверке"


def test_filter_and_stats():
    filtered = client.get("/api/applications", params={"status": "подано"})
    assert filtered.status_code == 200
    assert all(item["status"] == "подано" for item in filtered.json())

    stats = client.get("/api/stats")
    assert stats.status_code == 200
    stats_data = stats.json()
    assert stats_data["applicants_total"] >= 3
    assert "подано" in stats_data["applications_by_status"]
