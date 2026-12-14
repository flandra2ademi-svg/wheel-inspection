import sys
import time
from pathlib import Path

from app.services.pipeline import analyze_image

path = Path(sys.argv[1])
start = time.time()
result = analyze_image(path.read_bytes())
print(f"Koha: {time.time() - start:.1f}s")
for s in result["segments"]:
    print(f'{s["confidence"]:.2f}  {s["text"]}')
print(result["fields"])
