from __future__ import annotations

from collections import Counter
from pathlib import Path

from PIL import Image


def sample_dominant_color(img: Image.Image, x: int, y: int, w: int, h: int) -> str:
    """Sample the dominant color in a rectangular region of an image. Returns hex color string like '#1A1A2E'."""
    region = img.crop((x, y, x + w, y + h))
    region = region.resize((10, 10))
    pixels = list(region.getdata())
    quantized = [(r // 16 * 16, g // 16 * 16, b // 16 * 16) for r, g, b in pixels]
    counter = Counter(quantized)
    dominant = counter.most_common(1)[0][0]
    return f"#{dominant[0]:02X}{dominant[1]:02X}{dominant[2]:02X}"


def crop_region(
    img: Image.Image, x: int, y: int, w: int, h: int, output_path: str
) -> str:
    """Crop a region from an image and save to file. Returns the output path."""
    region = img.crop((x, y, x + w, y + h))
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    region.save(output_path)
    return output_path
