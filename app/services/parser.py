import re
from dataclasses import dataclass, asdict

VALID_SPEED = set("JKLMNPQRSTUHVWY")

SIZE_RE = re.compile(r"(\d{3})\s*/\s*(\d{2})")
RIM_AFTER_SIZE_RE = re.compile(r"\s*(?:Z?R|-)?\s*(\d{2})")
RIM_ANYWHERE_RE = re.compile(r"Z?R\s*(\d{2})\b")
LOAD_SPEED_RE = re.compile(r"\s*(\d{2,3})\s*([A-Z])\b")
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
    return re.sub(r"(?<=\d)O|O(?=\d)", "0", text.upper())


def _valid_rim(v: int) -> bool:
    return 12 <= v <= 24


def _valid_load(v: str) -> bool:
    return 50 <= int(v) <= 130


def parse_tire_text(text: str) -> TireInfo:
    """Cdo fushe nxirret vecmas; ajo qe nuk gjehet ose nuk eshte reale mbetet None."""
    info = TireInfo(raw_text=text)
    norm = _normalize(text)
    pos = None

    for m in SIZE_RE.finditer(norm):
        width, aspect = int(m.group(1)), int(m.group(2))
        if 125 <= width <= 355 and 25 <= aspect <= 85:
            info.width, info.aspect_ratio = width, aspect
            pos = m.end()
            break

    if pos is not None:
        r = RIM_AFTER_SIZE_RE.match(norm, pos)
        if r and _valid_rim(int(r.group(1))):
            info.rim_diameter = int(r.group(1))
            pos = r.end()

    if info.rim_diameter is None:
        for r in RIM_ANYWHERE_RE.finditer(norm):
            if _valid_rim(int(r.group(1))):
                info.rim_diameter = int(r.group(1))
                if pos is None:
                    pos = r.end()
                break

    if pos is None:
        return info

    ls = LOAD_SPEED_RE.match(norm, pos)
    if ls:
        load, speed = ls.groups()
        if _valid_load(load):
            info.load_index = int(load)
        if speed in VALID_SPEED:
            info.speed_rating = speed
    else:
        for t in TAIL_RE.finditer(norm, pos):
            load, speed = t.groups()
            if _valid_load(load) and speed in VALID_SPEED:
                info.load_index = int(load)
                info.speed_rating = speed
                break

    return info