import easyocr

ALLOWLIST = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/- "
_reader = None


def get_reader() -> easyocr.Reader:
    """Ngarkon modelin vetem nje here (ngarkimi eshte i ngadalte)."""
    global _reader
    if _reader is None:
        _reader = easyocr.Reader(["en"], gpu=False, model_storage_directory="models")
    return _reader


def read_text(image) -> list[dict]:
    results = get_reader().readtext(image, allowlist=ALLOWLIST)
    return [
        {"text": text, "confidence": round(float(conf), 3)}
        for _box, text, conf in results
    ]
