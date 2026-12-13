import re
from dataclasses import dataclass, asdict

VALID_SPEED = set("JKLMNPQRSTUHVWY")

# 205/55R16 91V  (toleron hapesira, ZR, vizë)
SIZE_RE = re.compile(
    r"(\d{3})\s*/\s*(\d{2})\s*(?:Z?R|-)?\s*(\d{2})"
    r"(?:\s*(\d{2,3})\s*([A-Z]))?"
)
TAIL_RE = re.compile(r"\b(\d{2,3})\s*([A-Z])\b")


@dataclass
class TireInfo:
    width: int | None = None
    aspect_ratio: int | None = None
    rim_diameter: int | None = None
    load_index: int | None = None
    speed_rating: str | None = None
    raw_text: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def _normalize(text: str) -> str:
    """Shkronja te medha + O -> 0 kur eshte ngjitur me shifra."""
    text = text.upper()
    return re.sub(r"(?<=\d)O|O(?=\d)", "0", text)


def parse_tire_text(text: str) -> TireInfo:
    info = TireInfo(raw_text=text)
    norm = _normalize(text)

    for m in SIZE_RE.finditer(norm):
        width, aspect, rim = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if not (125 <= width <= 355 and 25 <= aspect <= 85 and 12 <= rim <= 24):
            continue  # nuk duket si permasa reale, provo tjetren

        info.width, info.aspect_ratio, info.rim_diameter = width, aspect, rim

        load, speed = m.group(4), m.group(5)
        if not load:  # ndoshta OCR i ka ndare ne segmente te ndryshme
            tail = TAIL_RE.search(norm, m.end())
            if tail:
                load, speed = tail.groups()

        if load and 50 <= int(load) <= 130:
            info.load_index = int(load)
        if speed and speed in VALID_SPEED:
            info.speed_rating = speed
        break

    return info
