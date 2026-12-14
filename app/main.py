import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles
from app.database import (
    create_inspection,
    get_inspection,
    init_db,
    list_inspections,
)
from app.schemas import InspectionCreate, TireFields
from app.services.pipeline import analyze_image

UPLOAD_DIR = Path("uploads")
ALLOWED_TYPES = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
MAX_BYTES = 10 * 1024 * 1024
FIELD_NAMES = ["width", "aspect_ratio", "rim_diameter", "load_index", "speed_rating"]


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    UPLOAD_DIR.mkdir(exist_ok=True)
    yield


app = FastAPI(title="AI Wheel Inspection System", lifespan=lifespan)


def count_corrections(final: dict, original: TireFields | None) -> int:
    """Sa fusha ka ndryshuar njeriu krahasuar me sugjerimin e OCR-it."""
    if original is None:
        return 0
    orig = original.model_dump()
    return sum(1 for f in FIELD_NAMES if final.get(f) != orig.get(f))


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/analyze")
def analyze(file: UploadFile = File(...)):
    ext = ALLOWED_TYPES.get(file.content_type)
    if ext is None:
        raise HTTPException(status_code=415, detail="Lejohen vetem JPEG, PNG ose WebP")

    data = file.file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="Fotoja eshte shume e madhe (maks. 10 MB)")

    try:
        result = analyze_image(data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    filename = f"{uuid.uuid4().hex}{ext}"
    (UPLOAD_DIR / filename).write_bytes(data)
    return {"image_filename": filename, **result}


@app.post("/api/inspections", status_code=201)
def save_inspection(body: InspectionCreate):
    name = body.image_filename
    if name and (Path(name).name != name or not (UPLOAD_DIR / name).is_file()):
        raise HTTPException(status_code=400, detail="image_filename i pavlefshem")

    data = body.model_dump(exclude={"original"})
    data["corrected_fields"] = count_corrections(data, body.original)
    new_id = create_inspection(data)
    return get_inspection(new_id)


@app.get("/api/inspections")
def get_all_inspections():
    return list_inspections()


@app.get("/api/inspections/{inspection_id}")
def get_one_inspection(inspection_id: int):
    row = get_inspection(inspection_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Inspektimi nuk u gjet")
    return row																				

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.mount("/", StaticFiles(directory="static", html=True), name="static")