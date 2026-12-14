from app.database import (
    create_inspection,
    get_inspection,
    init_db,
    list_inspections,
)


def make_db(tmp_path):
    db = tmp_path / "test.db"
    init_db(db)
    return db


def test_create_and_get_inspection(tmp_path):
    db = make_db(tmp_path)
    new_id = create_inspection(
        {
            "image_filename": "tire1.jpg",
            "width": 205,
            "aspect_ratio": 55,
            "rim_diameter": 16,
            "load_index": 91,
            "speed_rating": "V",
            "ocr_raw_text": "205/55R16 91V",
            "corrected_fields": 1,
        },
        db,
    )
    row = get_inspection(new_id, db)
    assert row["width"] == 205
    assert row["speed_rating"] == "V"
    assert row["corrected_fields"] == 1
    assert row["created_at"]


def test_missing_fields_are_saved_as_null(tmp_path):
    db = make_db(tmp_path)
    new_id = create_inspection({"width": 215, "aspect_ratio": 55}, db)
    row = get_inspection(new_id, db)
    assert row["rim_diameter"] is None
    assert row["corrected_fields"] == 0


def test_list_returns_newest_first(tmp_path):
    db = make_db(tmp_path)
    first = create_inspection({"width": 205}, db)
    second = create_inspection({"width": 225}, db)
    ids = [r["id"] for r in list_inspections(db)]
    assert ids == [second, first]


def test_get_unknown_id_returns_none(tmp_path):
    db = make_db(tmp_path)
    assert get_inspection(999, db) is None