import pytest
from fastapi.testclient import TestClient

import app.database as database
import app.main as main


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    monkeypatch.setattr(main, "UPLOAD_DIR", tmp_path / "uploads")
    with TestClient(main.app) as c:
        yield c


def fake_analysis(data):
    return {"fields": {"width": 205}, "segments": []}


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_analyze_rejects_non_image(client):
    r = client.post("/api/analyze", files={"file": ("a.txt", b"hello", "text/plain")})
    assert r.status_code == 415


def test_analyze_invalid_image_returns_400(client, monkeypatch):
    def fail(data):
        raise ValueError("Skedari nuk eshte imazh i vlefshem")

    monkeypatch.setattr(main, "analyze_image", fail)
    r = client.post("/api/analyze", files={"file": ("a.png", b"junk", "image/png")})
    assert r.status_code == 400


def test_analyze_saves_image_and_returns_fields(client, monkeypatch, tmp_path):
    monkeypatch.setattr(main, "analyze_image", fake_analysis)
    r = client.post("/api/analyze", files={"file": ("tire.png", b"fake", "image/png")})
    assert r.status_code == 200
    body = r.json()
    assert body["fields"]["width"] == 205
    assert body["image_filename"].endswith(".png")
    assert (tmp_path / "uploads" / body["image_filename"]).is_file()


def test_save_counts_corrected_fields(client):
    r = client.post(
        "/api/inspections",
        json={
            "width": 205,
            "aspect_ratio": 55,
            "rim_diameter": 17,
            "original": {"width": 205, "aspect_ratio": 55, "rim_diameter": 16},
        },
    )
    assert r.status_code == 201
    assert r.json()["corrected_fields"] == 1


def test_save_rejects_invalid_values(client):
    r = client.post("/api/inspections", json={"width": 9999})
    assert r.status_code == 422


def test_save_rejects_path_traversal_filename(client):
    r = client.post("/api/inspections", json={"width": 205, "image_filename": "../secret.jpg"})
    assert r.status_code == 400


def test_get_unknown_inspection_returns_404(client):
    assert client.get("/api/inspections/999").status_code == 404


def test_full_flow_analyze_save_list_get(client, monkeypatch):
    monkeypatch.setattr(main, "analyze_image", fake_analysis)
    analysis = client.post(
        "/api/analyze", files={"file": ("tire.png", b"fake", "image/png")}
    ).json()

    saved = client.post(
        "/api/inspections",
        json={
            "image_filename": analysis["image_filename"],
            "width": 205,
            "original": analysis["fields"],
        },
    )
    assert saved.status_code == 201
    new_id = saved.json()["id"]

    listing = client.get("/api/inspections").json()
    assert [row["id"] for row in listing] == [new_id]
    assert client.get(f"/api/inspections/{new_id}").json()["width"] == 205