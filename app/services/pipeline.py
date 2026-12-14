from app.services.ocr import read_text
from app.services.parser import parse_tire_text
from app.services.preprocess import decode_image, preprocess


def analyze_image(data: bytes) -> dict:
    img = preprocess(decode_image(data))
    segments = read_text(img)
    text = " ".join(s["text"] for s in segments)
    info = parse_tire_text(text)
    return {"fields": info.to_dict(), "segments": segments}
