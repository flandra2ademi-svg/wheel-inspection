import cv2
import numpy as np

MAX_SIDE = 1600


def decode_image(data: bytes) -> np.ndarray:
    """Bajtet e fotos -> imazh OpenCV (BGR)."""
    arr = np.frombuffer(data, np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise ValueError("Skedari nuk eshte imazh i vlefshem")
    return img


def preprocess(img: np.ndarray) -> np.ndarray:
    """Zvogelim + gri + rritje kontrasti (CLAHE)."""
    h, w = img.shape[:2]
    scale = MAX_SIDE / max(h, w)
    if scale < 1:
        img = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    return clahe.apply(gray)
