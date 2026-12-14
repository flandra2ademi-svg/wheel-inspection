\# AI Wheel Inspection System



A small fullstack demo that shows how AI can help an automotive workshop read tire markings from a photo.



\*\*Core idea: AI-assisted extraction + human verification + structured database storage.\*\*



The OCR result is treated as a \*suggestion\*, not as truth. The user reviews and corrects every field before anything is saved, and the system records how many fields had to be corrected.



> This is a portfolio / learning project, not a commercial product.



\## Workflow



1\. The user uploads a photo of a tire sidewall.

2\. The backend preprocesses the image (OpenCV) and runs OCR (EasyOCR).

3\. A parser extracts the tire size fields from the raw OCR text:

&#x20;  width (205), aspect ratio (55), rim diameter (16), load index (91), speed rating (V).

4\. The results appear in an editable form next to the photo. Fields that were not recognized stay empty.

5\. The user corrects the values and confirms.

6\. The inspection is validated and stored in SQLite, together with the raw OCR text and the number of corrected fields.

7\. An inspection history page lists all saved inspections.



\## Tech stack



| Technology | Why |

|---|---|

| Python | Best ecosystem for image processing and OCR |

| FastAPI | Typed REST API, automatic validation (Pydantic) and interactive docs at `/docs` |

| OpenCV | Image decoding, resizing, grayscale and contrast enhancement (CLAHE) |

| EasyOCR | Ready-to-use OCR model, runs on CPU, no training needed |

| SQLite | Zero-setup database, enough for a single-user demo |

| HTML / CSS / JavaScript | No build step; the frontend uses `fetch` against the REST API |

| Pytest | Unit and API tests |



No extra frameworks or infrastructure were added on purpose.



\## Architecture



```text

Browser (HTML/CSS/JS)

&#x20;       |  fetch (JSON / multipart)

&#x20;       v

FastAPI  (app/main.py)  ---- validation: Pydantic (app/schemas.py)

&#x20;       |

&#x20;       |--> services/preprocess.py   OpenCV: decode, resize, grayscale, CLAHE

&#x20;       |--> services/ocr.py          EasyOCR: text + confidence per segment

&#x20;       |--> services/parser.py       regex parser + plausibility checks

&#x20;       |

&#x20;       v

SQLite (app/database.py)  <-- inspections table

```



Design decisions:



\- \*\*The parser is separate from OCR.\*\* It is plain Python, so it is fully unit-tested without images.

\- \*\*Each field is extracted independently.\*\* If OCR misreads the rim diameter, the width and aspect ratio are still returned.

\- \*\*Implausible values are rejected, not guessed\*\* (for example a rim diameter of 99 inches).

\- \*\*`/api/analyze` does not save anything.\*\* Only the user's confirmation (`POST /api/inspections`) writes to the database.

\- \*\*The server counts corrections.\*\* The client sends the final values and the original OCR suggestion; the backend computes `corrected\_fields`, so it cannot be spoofed.

\- \*\*Uploads are stored under random UUID names\*\*, and file names sent by the client are checked against path traversal.

\- \*\*SQL uses parameterized queries\*\* (`?` placeholders).



\## Project structure



```text

app/

&#x20; main.py            FastAPI app and REST endpoints

&#x20; schemas.py         Pydantic models and validation rules

&#x20; database.py        SQLite access

&#x20; services/

&#x20;   preprocess.py    image processing (OpenCV)

&#x20;   ocr.py           OCR (EasyOCR)

&#x20;   parser.py        tire size parser

&#x20;   pipeline.py      preprocess -> OCR -> parser

static/              frontend (index.html, history.html, JS, CSS)

tests/               parser, database and API tests

try\_ocr.py           command-line helper to test OCR on a photo

```



\## API



| Method | Endpoint | Description |

|---|---|---|

| GET | `/api/health` | Health check |

| POST | `/api/analyze` | Upload a photo (JPEG/PNG/WebP, max 10 MB). Returns extracted fields and OCR segments with confidence. Saves nothing to the database. |

| POST | `/api/inspections` | Save a confirmed inspection |

| GET | `/api/inspections` | List inspections, newest first |

| GET | `/api/inspections/{id}` | Get one inspection (404 if missing) |



Interactive documentation: `http://127.0.0.1:8000/docs`



\## Getting started (Windows, PowerShell)



```powershell

git clone https://github.com/flandra2ademi-svg/wheel-inspection.git

cd wheel-inspection

python -m venv .venv

.\\.venv\\Scripts\\Activate.ps1

pip install -r requirements.txt

uvicorn app.main:app --reload

```



Open `http://127.0.0.1:8000`.



Notes:



\- Requires Python 3.12. EasyOCR installs PyTorch (CPU), which is large.

\- The first analysis downloads the OCR models (about 100 MB) into `./models` and takes longer.

\- The database file `inspections.db` is created automatically.



\## Tests



```powershell

python -m pytest -q

```



The API tests use a temporary database and replace the OCR step with a fake, so they run without EasyOCR inference.



\## Results on real photos



The pipeline was tried on 4 tire photos found online (not included in the repository). This is a very small sample, so it shows behavior, not a benchmark.



| Photo | Result |

|---|---|

| 1 | Nothing usable (size not recognized) |

| 2 | Width and aspect ratio correct; rim misread by OCR |

| 3 | Width, aspect ratio and rim correct |

| 4 | Width, aspect ratio and rim correct |



Load index and speed rating were not recognized by OCR in any of the photos; the user fills them in.



\## Limitations



\- OCR on tire sidewalls is hard: black-on-black embossed text, low contrast, curved text and small characters. Accuracy depends strongly on the photo.

\- Load index and speed rating (small text) are often missed.

\- There is no per-field confidence yet, only confidence per OCR segment.

\- Single user, no authentication, no roles.

\- Images are stored on the local disk.

\- Tested on a small number of photos, not on a labeled dataset.



\## What I would improve in a production version



\- Detect and crop the tire text region before OCR; correct the curvature of the text.

\- Evaluate OCR accuracy on a labeled dataset and compare engines or fine-tune a model.

\- Per-field confidence, with low-confidence fields highlighted in the form.

\- Use the stored corrections as feedback data to improve the parser and model.

\- PostgreSQL, object storage for images, database migrations.

\- Authentication, workshop and customer entities, audit trail.

\- Background job queue for OCR, so slow requests do not block the API.

\- Mobile capture workflow with guidance for taking a good photo.

\- CI pipeline and Docker deployment.


