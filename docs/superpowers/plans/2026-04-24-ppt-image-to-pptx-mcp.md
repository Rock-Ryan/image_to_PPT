# PPT Image to Editable PPTX MCP Server — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Python MCP Server that converts PPT slide images into editable .pptx files using PaddleOCR + Vision LLM + python-pptx.

**Architecture:** 4-step pipeline (OCR → Vision LLM → Merge → PPTX generation) exposed via 3 MCP tools (analyze_slide, image_to_pptx, batch_convert) using FastMCP stdio transport.

**Tech Stack:** Python 3.10+, FastMCP, PaddleOCR, python-pptx, Pillow, Anthropic/OpenAI SDK, Pydantic

---

## File Structure

| File | Responsibility |
|------|---------------|
| `pyproject.toml` | Project metadata and dependencies |
| `.env.example` | Configuration template |
| `src/__init__.py` | Package init |
| `src/server.py` | MCP Server entry, tool registration |
| `src/models/schema.py` | Pydantic data models for pipeline |
| `src/utils/config.py` | Environment variable / .env loading |
| `src/utils/coord.py` | Pixel ↔ inch ↔ EMU coordinate conversion |
| `src/utils/image.py` | Image preprocessing, crop, color sampling |
| `src/pipeline/ocr.py` | PaddleOCR wrapper with box merging |
| `src/pipeline/vision.py` | Multi-model Vision LLM routing |
| `src/pipeline/merge.py` | OCR + LLM result alignment |
| `src/pipeline/generator.py` | python-pptx PPTX generation |
| `src/pipeline/engine.py` | Pipeline orchestration |
| `tests/test_coord.py` | Coordinate conversion tests |
| `tests/test_image.py` | Image utility tests |
| `tests/test_ocr.py` | OCR wrapper tests |
| `tests/test_vision.py` | Vision LLM tests |
| `tests/test_merge.py` | Merge logic tests |
| `tests/test_generator.py` | PPTX generator tests |
| `tests/test_engine.py` | Integration tests |

---

### Task 1: Project Scaffolding and Dependencies

**Files:**
- Create: `pyproject.toml`
- Create: `.env.example`
- Create: `src/__init__.py`
- Create: `src/pipeline/__init__.py`
- Create: `src/models/__init__.py`
- Create: `src/utils/__init__.py`
- Create: `tests/__init__.py`

- [ ] **Step 1: Create pyproject.toml**

```toml
[project]
name = "ppt-image-to-pptx"
version = "0.1.0"
description = "MCP Server that converts PPT slide images into editable .pptx files"
requires-python = ">=3.10"
dependencies = [
    "fastmcp>=0.1.0",
    "paddleocr>=2.8.0",
    "paddlepaddle>=2.6.0",
    "python-pptx>=1.0.0",
    "Pillow>=10.0.0",
    "httpx>=0.27.0",
    "anthropic>=0.30.0",
    "openai>=1.30.0",
    "pydantic>=2.0.0",
    "python-dotenv>=1.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-asyncio>=0.23.0",
]

[build-system]
requires = ["setuptools>=68.0"]
build-backend = "setuptools.build_meta"

[tool.pytest.ini_options]
testpaths = ["tests"]
asyncio_mode = "auto"
```

- [ ] **Step 2: Create .env.example**

```env
# Vision LLM API Keys
CLAUDE_API_KEY=
OPENAI_API_KEY=
QWEN_API_KEY=
QWEN_MODEL=qwen-vl-max

# Default settings
DEFAULT_VISION_MODEL=claude
PADDLE_OCR_LANG=ch
PADDLE_USE_GPU=false
DEFAULT_SLIDE_WIDTH=13.33
DEFAULT_SLIDE_HEIGHT=7.5
```

- [ ] **Step 3: Create all __init__.py files**

`src/__init__.py`:
```python
```

`src/pipeline/__init__.py`:
```python
```

`src/models/__init__.py`:
```python
```

`src/utils/__init__.py`:
```python
```

`tests/__init__.py`:
```python
```

- [ ] **Step 4: Install Python and create virtual environment**

```bash
# User must install Python 3.10+ first if not available
# Then:
cd D:/Users/zhang.yan160/Desktop/PPTSKI
python -m venv .venv
.venv/Scripts/python.exe -m pip install --upgrade pip
.venv/Scripts/pip.exe install -e ".[dev]"
```

- [ ] **Step 5: Commit**

```bash
git init
git add pyproject.toml .env.example src/__init__.py src/pipeline/__init__.py src/models/__init__.py src/utils/__init__.py tests/__init__.py
git commit -m "feat: scaffold project structure and dependencies"
```

---

### Task 2: Pydantic Data Models

**Files:**
- Create: `src/models/schema.py`
- Create: `tests/test_schema.py`

- [ ] **Step 1: Write failing test for schema**

`tests/test_schema.py`:
```python
from src.models.schema import (
    BBox, TextStyle, TextElement, ShapeElement, ImageElement,
    SlideAnalysis, PptxOutput, BatchResult,
)


def test_bbox_creation():
    bbox = BBox(x=10, y=20, width=100, height=50)
    assert bbox.x == 10
    assert bbox.y == 20
    assert bbox.width == 100
    assert bbox.height == 50


def test_text_style_defaults():
    style = TextStyle()
    assert style.font_name is None
    assert style.bold is False
    assert style.color is None


def test_text_element():
    elem = TextElement(
        type="text",
        content="Hello",
        bbox=BBox(x=0, y=0, width=100, height=30),
        style=TextStyle(font_name="Arial", font_size=24, bold=True, color="#000000"),
    )
    assert elem.type == "text"
    assert elem.content == "Hello"
    assert elem.style.bold is True


def test_shape_element():
    elem = ShapeElement(
        type="shape",
        shape_type="rect",
        bbox=BBox(x=0, y=0, width=1920, height=1080),
        fill_color="#F0F4FF",
        border_color=None,
    )
    assert elem.shape_type == "rect"
    assert elem.fill_color == "#F0F4FF"


def test_image_element():
    elem = ImageElement(
        type="image",
        bbox=BBox(x=800, y=200, width=300, height=250),
        source="extracted_region_0.png",
    )
    assert elem.type == "image"
    assert elem.source == "extracted_region_0.png"


def test_slide_analysis():
    analysis = SlideAnalysis(
        image_size={"width": 1920, "height": 1080},
        elements=[],
        background_color="#FFFFFF",
    )
    assert analysis.image_size["width"] == 1920
    assert analysis.background_color == "#FFFFFF"


def test_pptx_output():
    output = PptxOutput(
        output_path="out.pptx",
        elements_count={"text": 5, "shape": 3, "image": 1},
        status="success",
    )
    assert output.status == "success"


def test_batch_result():
    result = BatchResult(
        output_path="merged.pptx",
        total_slides=2,
        results=[
            PptxOutput(output_path="a.pptx", elements_count={"text": 1, "shape": 0, "image": 0}, status="success"),
            PptxOutput(output_path="b.pptx", elements_count={"text": 2, "shape": 1, "image": 0}, status="success"),
        ],
    )
    assert result.total_slides == 2
```

- [ ] **Step 2: Run test to verify it fails**

```bash
.venv/Scripts/python.exe -m pytest tests/test_schema.py -v
```
Expected: FAIL — `ModuleNotFoundError: No module named 'src'`

- [ ] **Step 3: Write schema implementation**

`src/models/schema.py`:
```python
from __future__ import annotations

from typing import Optional, Literal

from pydantic import BaseModel


class BBox(BaseModel):
    """Bounding box in pixel coordinates."""
    x: int
    y: int
    width: int
    height: int


class TextStyle(BaseModel):
    """Font and color styling for a text element."""
    font_name: Optional[str] = None
    font_size: Optional[int] = None
    bold: bool = False
    italic: bool = False
    color: Optional[str] = None  # hex like "#1A1A2E"
    alignment: Literal["left", "center", "right"] = "left"


class TextElement(BaseModel):
    """A text region extracted from the slide image."""
    type: Literal["text"] = "text"
    content: str
    bbox: BBox
    style: TextStyle = TextStyle()
    role: Optional[str] = None  # title, subtitle, body, list_item, note, page_number
    confidence: float = 0.0


class ShapeElement(BaseModel):
    """A shape (rect, oval, line, etc.) detected in the slide."""
    type: Literal["shape"] = "shape"
    shape_type: str  # rect, oval, round_rect, line
    bbox: BBox
    fill_color: Optional[str] = None
    border_color: Optional[str] = None
    role: Optional[str] = None  # accent_bar, container, divider, etc.


class ImageElement(BaseModel):
    """An image/icon region extracted from the slide."""
    type: Literal["image"] = "image"
    bbox: BBox
    source: str  # filename of cropped image region


# Union type for any slide element
SlideElement = TextElement | ShapeElement | ImageElement


class SlideAnalysis(BaseModel):
    """Structured analysis result for a single slide image."""
    image_size: dict[str, int]  # {"width": W, "height": H}
    elements: list[SlideElement]
    background_color: Optional[str] = None


class PptxOutput(BaseModel):
    """Result of converting a single image to PPTX."""
    output_path: str
    elements_count: dict[str, int]
    status: str  # "success" or "error"
    error: Optional[str] = None


class BatchResult(BaseModel):
    """Result of batch converting multiple images."""
    output_path: str
    total_slides: int
    results: list[PptxOutput]


# --- Internal pipeline models (not exposed via MCP) ---


class OcrResult(BaseModel):
    """Raw output from PaddleOCR for one text block."""
    text: str
    bbox: list[list[int]]  # [[x1,y1],[x2,y2],[x3,y3],[x4,y4]]
    confidence: float


class VisionElement(BaseModel):
    """Single element from Vision LLM output."""
    type: str  # text, shape, image
    role: Optional[str] = None
    style_hint: Optional[str] = None  # large_bold, normal, small
    color: Optional[str] = None
    shape_type: Optional[str] = None
    fill_color: Optional[str] = None


class VisionResult(BaseModel):
    """Structured output from Vision LLM."""
    layout_type: str = "unknown"
    background_color: Optional[str] = None
    color_scheme: dict[str, str] = {}
    elements: list[VisionElement] = []
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
.venv/Scripts/python.exe -m pytest tests/test_schema.py -v
```
Expected: 7 passed

- [ ] **Step 5: Commit**

```bash
git add src/models/schema.py tests/test_schema.py
git commit -m "feat: add Pydantic data models for pipeline"
```

---

### Task 3: Utility Modules (config, coord, image)

**Files:**
- Create: `src/utils/config.py`
- Create: `src/utils/coord.py`
- Create: `src/utils/image.py`
- Create: `tests/test_coord.py`
- Create: `tests/test_image.py`

- [ ] **Step 1: Write failing tests for coord module**

`tests/test_coord.py`:
```python
from src.utils.coord import px_to_inches, inches_to_emu, bbox_px_to_inches


def test_px_to_inches():
    # 1920px image width, 13.33 inch slide width → scale = 144
    scale = 1920 / 13.33
    result = px_to_inches(960, scale)
    assert abs(result - 6.665) < 0.01


def test_inches_to_emu():
    # 1 inch = 914400 EMU
    assert inches_to_emu(1.0) == 914400
    assert inches_to_emu(0.5) == 457200


def test_bbox_px_to_inches():
    scale = 1920 / 13.33
    result = bbox_px_to_inches(
        x_px=120, y_px=80, w_px=400, h_px=60, scale=scale, slide_height_px=1080, slide_height_in=7.5
    )
    assert abs(result["left"] - 0.833) < 0.01
    assert abs(result["top"] - 0.556) < 0.01
    assert result["width"] > 0
    assert result["height"] > 0
```

- [ ] **Step 2: Write failing tests for image module**

`tests/test_image.py`:
```python
import os
import tempfile
from PIL import Image
from src.utils.image import sample_dominant_color, crop_region


def test_sample_dominant_color():
    # Create a 100x100 red image
    img = Image.new("RGB", (100, 100), (255, 0, 0))
    color = sample_dominant_color(img, 10, 10, 80, 80)
    assert color.startswith("#")
    # Should be close to red
    r = int(color[1:3], 16)
    assert r > 200


def test_crop_region():
    # Create a 200x200 image
    img = Image.new("RGB", (200, 200), (0, 128, 255))
    with tempfile.TemporaryDirectory() as tmpdir:
        out_path = os.path.join(tmpdir, "crop.png")
        result = crop_region(img, 50, 50, 100, 100, out_path)
        assert os.path.exists(result)
        cropped = Image.open(result)
        assert cropped.size == (100, 100)
```

- [ ] **Step 3: Run tests to verify they fail**

```bash
.venv/Scripts/python.exe -m pytest tests/test_coord.py tests/test_image.py -v
```
Expected: FAIL

- [ ] **Step 4: Implement config module**

`src/utils/config.py`:
```python
from __future__ import annotations

import os
from dotenv import load_dotenv

load_dotenv()


def get_env(key: str, default: str = "") -> str:
    return os.getenv(key, default)


def get_env_float(key: str, default: float = 0.0) -> float:
    return float(os.getenv(key, str(default)))


def get_env_bool(key: str, default: bool = False) -> bool:
    return os.getenv(key, str(default)).lower() in ("true", "1", "yes")


# API Keys
CLAUDE_API_KEY: str = get_env("CLAUDE_API_KEY")
OPENAI_API_KEY: str = get_env("OPENAI_API_KEY")
QWEN_API_KEY: str = get_env("QWEN_API_KEY")
QWEN_MODEL: str = get_env("QWEN_MODEL", "qwen-vl-max")

# Defaults
DEFAULT_VISION_MODEL: str = get_env("DEFAULT_VISION_MODEL", "claude")
PADDLE_OCR_LANG: str = get_env("PADDLE_OCR_LANG", "ch")
PADDLE_USE_GPU: bool = get_env_bool("PADDLE_USE_GPU", False)
DEFAULT_SLIDE_WIDTH: float = get_env_float("DEFAULT_SLIDE_WIDTH", 13.33)
DEFAULT_SLIDE_HEIGHT: float = get_env_float("DEFAULT_SLIDE_HEIGHT", 7.5)
```

- [ ] **Step 5: Implement coord module**

`src/utils/coord.py`:
```python
from __future__ import annotations


EMU_PER_INCH = 914400


def px_to_inches(px: float, scale: float) -> float:
    """Convert pixel value to inches given a scale factor (px_per_inch)."""
    return px / scale


def inches_to_emu(inches: float) -> int:
    """Convert inches to EMU (English Metric Units)."""
    return int(inches * EMU_PER_INCH)


def bbox_px_to_inches(
    x_px: int,
    y_px: int,
    w_px: int,
    h_px: int,
    scale: float,
    slide_height_px: int,
    slide_height_in: float,
) -> dict[str, float]:
    """Convert a bounding box from pixel coords to inches.

    Args:
        x_px, y_px: Top-left corner in pixels
        w_px, h_px: Width and height in pixels
        scale: pixels per inch (image_width_px / slide_width_in)
        slide_height_px: Image height in pixels
        slide_height_in: Slide height in inches
    """
    y_scale = slide_height_px / slide_height_in
    return {
        "left": px_to_inches(x_px, scale),
        "top": px_to_inches(y_px, y_scale),
        "width": px_to_inches(w_px, scale),
        "height": px_to_inches(h_px, y_scale),
    }
```

- [ ] **Step 6: Implement image module**

`src/utils/image.py`:
```python
from __future__ import annotations

from collections import Counter
from pathlib import Path

from PIL import Image


def sample_dominant_color(img: Image.Image, x: int, y: int, w: int, h: int) -> str:
    """Sample the dominant color in a rectangular region of an image.

    Returns hex color string like '#1A1A2E'.
    """
    region = img.crop((x, y, x + w, y + h))
    # Resize to small size for faster sampling
    region = region.resize((10, 10))
    pixels = list(region.getdata())
    # Quantize to reduce noise (round each channel to nearest 16)
    quantized = [(r // 16 * 16, g // 16 * 16, b // 16 * 16) for r, g, b in pixels]
    counter = Counter(quantized)
    dominant = counter.most_common(1)[0][0]
    return f"#{dominant[0]:02X}{dominant[1]:02X}{dominant[2]:02X}"


def crop_region(
    img: Image.Image, x: int, y: int, w: int, h: int, output_path: str
) -> str:
    """Crop a region from an image and save to file.

    Returns the output path.
    """
    region = img.crop((x, y, x + w, y + h))
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    region.save(output_path)
    return output_path
```

- [ ] **Step 7: Run tests to verify they pass**

```bash
.venv/Scripts/python.exe -m pytest tests/test_coord.py tests/test_image.py -v
```
Expected: 4 passed

- [ ] **Step 8: Commit**

```bash
git add src/utils/config.py src/utils/coord.py src/utils/image.py tests/test_coord.py tests/test_image.py
git commit -m "feat: add utility modules (config, coord, image)"
```

---

### Task 4: PaddleOCR Wrapper

**Files:**
- Create: `src/pipeline/ocr.py`
- Create: `tests/test_ocr.py`

- [ ] **Step 1: Write failing test for OCR module**

`tests/test_ocr.py`:
```python
import os
import tempfile
from PIL import Image
from src.pipeline.ocr import OcrExtractor, merge_boxes_on_same_line


def test_merge_boxes_on_same_line():
    boxes = [
        {"text": "Hello", "bbox": [[10, 50], [60, 50], [60, 80], [10, 80]], "confidence": 0.99},
        {"text": "World", "bbox": [[70, 50], [120, 50], [120, 80], [70, 80]], "confidence": 0.98},
        {"text": "Second", "bbox": [[10, 150], [80, 150], [80, 180], [10, 180]], "confidence": 0.97},
    ]
    merged = merge_boxes_on_same_line(boxes, y_threshold=20)
    # First two boxes on same line should be merged
    assert len(merged) == 2
    assert merged[0]["text"] == "Hello World"
    assert merged[1]["text"] == "Second"


def test_merge_boxes_no_merge_needed():
    boxes = [
        {"text": "A", "bbox": [[10, 50], [30, 50], [30, 70], [10, 70]], "confidence": 0.99},
        {"text": "B", "bbox": [[10, 200], [30, 200], [30, 220], [10, 220]], "confidence": 0.99},
    ]
    merged = merge_boxes_on_same_line(boxes, y_threshold=20)
    assert len(merged) == 2


def test_ocr_extractor_init():
    extractor = OcrExtractor(lang="ch", use_gpu=False)
    assert extractor.lang == "ch"
    assert extractor.use_gpu is False


def test_ocr_extractor_run_on_test_image():
    # Create a simple image with text for integration test
    img = Image.new("RGB", (800, 200), "white")
    from PIL import ImageDraw, ImageFont
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 40)
    except OSError:
        font = ImageFont.load_default()
    draw.text((50, 50), "Hello Test", fill="black", font=font)

    with tempfile.TemporaryDirectory() as tmpdir:
        img_path = os.path.join(tmpdir, "test.png")
        img.save(img_path)

        extractor = OcrExtractor(lang="en", use_gpu=False)
        results = extractor.run(img_path)
        # Should detect at least one text block
        assert isinstance(results, list)
```

- [ ] **Step 2: Run test to verify it fails**

```bash
.venv/Scripts/python.exe -m pytest tests/test_ocr.py -v
```
Expected: FAIL

- [ ] **Step 3: Implement OCR module**

`src/pipeline/ocr.py`:
```python
from __future__ import annotations

import logging
from typing import Any

from src.models.schema import OcrResult

logger = logging.getLogger(__name__)


def merge_boxes_on_same_line(
    boxes: list[dict[str, Any]], y_threshold: int = 20
) -> list[dict[str, Any]]:
    """Merge OCR text boxes that are on the same horizontal line.

    Groups boxes by y-coordinate (within y_threshold), then merges
    boxes within each group by x-coordinate order.
    """
    if not boxes:
        return []

    # Sort by y center, then x
    def y_center(box: dict) -> float:
        coords = box["bbox"]
        return sum(c[1] for c in coords) / 4

    def x_left(box: dict) -> float:
        return min(c[0] for c in box["bbox"])

    sorted_boxes = sorted(boxes, key=lambda b: (y_center(b), x_left(b)))

    lines: list[list[dict[str, Any]]] = []
    current_line: list[dict[str, Any]] = [sorted_boxes[0]]
    current_y = y_center(sorted_boxes[0])

    for box in sorted_boxes[1:]:
        box_y = y_center(box)
        if abs(box_y - current_y) <= y_threshold:
            current_line.append(box)
        else:
            lines.append(current_line)
            current_line = [box]
            current_y = box_y
    lines.append(current_line)

    # Merge boxes within each line
    result = []
    for line in lines:
        if len(line) == 1:
            result.append(line[0])
            continue

        # Sort by x position
        line.sort(key=x_left)

        # Merge bounding boxes
        all_x = [c[0] for b in line for c in b["bbox"]]
        all_y = [c[1] for b in line for c in b["bbox"]]
        min_x, max_x = min(all_x), max(all_x)
        min_y, max_y = min(all_y), max(all_y)

        merged_text = " ".join(b["text"] for b in line)
        avg_confidence = sum(b["confidence"] for b in line) / len(line)

        result.append({
            "text": merged_text,
            "bbox": [[min_x, min_y], [max_x, min_y], [max_x, max_y], [min_x, max_y]],
            "confidence": avg_confidence,
        })

    return result


class OcrExtractor:
    """Wraps PaddleOCR for text detection and recognition."""

    def __init__(self, lang: str = "ch", use_gpu: bool = False):
        self.lang = lang
        self.use_gpu = use_gpu
        self._ocr = None

    def _init_ocr(self):
        """Lazy-load PaddleOCR to avoid slow import at module level."""
        if self._ocr is None:
            from paddleocr import PaddleOCR
            self._ocr = PaddleOCR(
                use_angle_cls=True,
                lang=self.lang,
                use_gpu=self.use_gpu,
                show_log=False,
            )

    def run(self, image_path: str) -> list[OcrResult]:
        """Run OCR on an image and return structured results.

        Args:
            image_path: Absolute path to the image file.

        Returns:
            List of OcrResult with text, bounding box, and confidence.
        """
        try:
            self._init_ocr()
        except Exception as e:
            logger.error(f"Failed to initialize PaddleOCR: {e}")
            return []

        try:
            raw_results = self._ocr.ocr(image_path, cls=True)
        except Exception as e:
            logger.error(f"PaddleOCR failed on {image_path}: {e}")
            return []

        if not raw_results or not raw_results[0]:
            return []

        boxes = []
        for line in raw_results[0]:
            bbox_coords = line[0]  # [[x1,y1],[x2,y2],[x3,y3],[x4,y4]]
            text = line[1][0]
            confidence = line[1][1]
            boxes.append({
                "text": text,
                "bbox": [[int(c[0]), int(c[1])] for c in bbox_coords],
                "confidence": confidence,
            })

        # Merge fragments on same line
        merged = merge_boxes_on_same_line(boxes)

        return [
            OcrResult(text=b["text"], bbox=b["bbox"], confidence=b["confidence"])
            for b in merged
        ]
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
.venv/Scripts/python.exe -m pytest tests/test_ocr.py -v
```
Expected: 4 passed (the integration test with PaddleOCR may be slow on first run due to model download)

- [ ] **Step 5: Commit**

```bash
git add src/pipeline/ocr.py tests/test_ocr.py
git commit -m "feat: add PaddleOCR wrapper with box merging"
```

---

### Task 5: Vision LLM Module

**Files:**
- Create: `src/pipeline/vision.py`
- Create: `tests/test_vision.py`

- [ ] **Step 1: Write failing test for Vision module**

`tests/test_vision.py`:
```python
import base64
import os
import tempfile
from PIL import Image
from src.pipeline.vision import VisionAnalyzer, build_vision_prompt


def test_build_vision_prompt():
    prompt = build_vision_prompt()
    assert "title" in prompt.lower()
    assert "shape" in prompt.lower()
    assert "color" in prompt.lower()


def test_vision_analyzer_init():
    analyzer = VisionAnalyzer(model="claude", api_key="test-key")
    assert analyzer.model == "claude"


def test_vision_analyzer_none_model():
    analyzer = VisionAnalyzer(model="none")
    result = analyzer.analyze("fake_path.png")
    assert result.layout_type == "unknown"
    assert result.elements == []


def test_vision_analyzer_analyze_with_test_image():
    # Create a simple test image
    img = Image.new("RGB", (800, 600), "white")
    with tempfile.TemporaryDirectory() as tmpdir:
        img_path = os.path.join(tmpdir, "test.png")
        img.save(img_path)

        # Test with none model (no API call)
        analyzer = VisionAnalyzer(model="none")
        result = analyzer.analyze(img_path)
        assert result.layout_type == "unknown"
```

- [ ] **Step 2: Run test to verify it fails**

```bash
.venv/Scripts/python.exe -m pytest tests/test_vision.py -v
```
Expected: FAIL

- [ ] **Step 3: Implement Vision module**

`src/pipeline/vision.py`:
```python
from __future__ import annotations

import base64
import json
import logging
from pathlib import Path

from src.models.schema import VisionResult, VisionElement

logger = logging.getLogger(__name__)


def build_vision_prompt() -> str:
    """Build the prompt sent to the Vision LLM."""
    return """Analyze this PowerPoint slide image and extract structured information.

Return a JSON object with this exact structure:
{
    "layout_type": "one of: title_slide, title_and_content, two_column, blank, section_header, comparison, content_with_caption, unknown",
    "background_color": "hex color like #FFFFFF or null",
    "color_scheme": {
        "primary": "hex color of primary/dominant color",
        "accent": "hex color of accent/highlight color",
        "text": "hex color of main text"
    },
    "elements": [
        {
            "type": "text",
            "role": "one of: title, subtitle, body, list_item, note, page_number, caption",
            "style_hint": "one of: large_bold, large_normal, medium_bold, medium_normal, small_bold, small_normal",
            "color": "hex color of this text"
        },
        {
            "type": "shape",
            "shape_type": "one of: rect, oval, round_rect, line, triangle",
            "role": "one of: accent_bar, container, divider, background_fill, decoration, icon_bg",
            "fill_color": "hex color or null"
        },
        {
            "type": "image",
            "role": "one of: illustration, icon, logo, photo, chart, diagram"
        }
    ]
}

Rules:
- List elements in visual reading order (top-to-bottom, left-to-right)
- Identify ALL visible elements - do not skip any
- For text elements, estimate role from size/position (large top = title, etc.)
- For shape elements, describe the shape type and fill color
- For image/icon regions, just identify the role
- Do NOT include coordinates - those come from OCR
- Be precise about colors - sample from the image"""


def _encode_image(image_path: str) -> str:
    """Encode an image file to base64."""
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def _get_media_type(image_path: str) -> str:
    """Determine media type from file extension."""
    ext = Path(image_path).suffix.lower()
    return {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".bmp": "image/bmp",
        ".webp": "image/webp",
    }.get(ext, "image/png")


class VisionAnalyzer:
    """Analyze slide images using Vision LLMs."""

    def __init__(self, model: str = "claude", api_key: str | None = None):
        self.model = model
        self.api_key = api_key

    def analyze(self, image_path: str) -> VisionResult:
        """Analyze a slide image and return structured layout/style data.

        Args:
            image_path: Absolute path to the slide image.

        Returns:
            VisionResult with layout type, colors, and element descriptions.
        """
        if self.model == "none":
            return VisionResult()

        if not Path(image_path).exists():
            logger.error(f"Image not found: {image_path}")
            return VisionResult()

        try:
            if self.model == "claude":
                return self._analyze_claude(image_path)
            elif self.model == "openai":
                return self._analyze_openai(image_path)
            elif self.model == "qwen":
                return self._analyze_qwen(image_path)
            else:
                logger.error(f"Unknown vision model: {self.model}")
                return VisionResult()
        except Exception as e:
            logger.error(f"Vision LLM analysis failed ({self.model}): {e}")
            return VisionResult()

    def _analyze_claude(self, image_path: str) -> VisionResult:
        """Analyze using Claude API."""
        import anthropic
        from src.utils.config import CLAUDE_API_KEY

        api_key = self.api_key or CLAUDE_API_KEY
        client = anthropic.Anthropic(api_key=api_key)

        img_b64 = _encode_image(image_path)
        media_type = _get_media_type(image_path)

        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4096,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": img_b64,
                            },
                        },
                        {
                            "type": "text",
                            "text": build_vision_prompt(),
                        },
                    ],
                }
            ],
        )

        return self._parse_response(response.content[0].text)

    def _analyze_openai(self, image_path: str) -> VisionResult:
        """Analyze using OpenAI GPT-4o API."""
        from openai import OpenAI
        from src.utils.config import OPENAI_API_KEY

        api_key = self.api_key or OPENAI_API_KEY
        client = OpenAI(api_key=api_key)

        img_b64 = _encode_image(image_path)
        media_type = _get_media_type(image_path)

        response = client.chat.completions.create(
            model="gpt-4o",
            max_tokens=4096,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{media_type};base64,{img_b64}",
                            },
                        },
                        {
                            "type": "text",
                            "text": build_vision_prompt(),
                        },
                    ],
                }
            ],
        )

        return self._parse_response(response.choices[0].message.content)

    def _analyze_qwen(self, image_path: str) -> VisionResult:
        """Analyze using Qwen VL API."""
        from openai import OpenAI
        from src.utils.config import QWEN_API_KEY, QWEN_MODEL

        api_key = self.api_key or QWEN_API_KEY
        client = OpenAI(
            api_key=api_key,
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        )

        img_b64 = _encode_image(image_path)
        media_type = _get_media_type(image_path)

        response = client.chat.completions.create(
            model=QWEN_MODEL,
            max_tokens=4096,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{media_type};base64,{img_b64}",
                            },
                        },
                        {
                            "type": "text",
                            "text": build_vision_prompt(),
                        },
                    ],
                }
            ],
        )

        return self._parse_response(response.choices[0].message.content)

    def _parse_response(self, text: str) -> VisionResult:
        """Parse LLM text response into VisionResult."""
        try:
            # Strip markdown code fences if present
            text = text.strip()
            if text.startswith("```"):
                lines = text.split("\n")
                text = "\n".join(lines[1:-1])

            data = json.loads(text)
            elements = [
                VisionElement(**elem) for elem in data.get("elements", [])
            ]
            return VisionResult(
                layout_type=data.get("layout_type", "unknown"),
                background_color=data.get("background_color"),
                color_scheme=data.get("color_scheme", {}),
                elements=elements,
            )
        except (json.JSONDecodeError, KeyError) as e:
            logger.error(f"Failed to parse Vision LLM response: {e}")
            logger.debug(f"Raw response: {text[:500]}")
            return VisionResult()
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
.venv/Scripts/python.exe -m pytest tests/test_vision.py -v
```
Expected: 4 passed (none-model tests only; API tests require keys)

- [ ] **Step 5: Commit**

```bash
git add src/pipeline/vision.py tests/test_vision.py
git commit -m "feat: add Vision LLM analyzer with multi-model routing"
```

---

### Task 6: Merge Module

**Files:**
- Create: `src/pipeline/merge.py`
- Create: `tests/test_merge.py`

- [ ] **Step 1: Write failing test for merge module**

`tests/test_merge.py`:
```python
from src.models.schema import OcrResult, VisionResult, VisionElement
from src.pipeline.merge import merge_ocr_and_vision, infer_heuristic_style


def test_merge_aligned_results():
    ocr_results = [
        OcrResult(text="Title", bbox=[[10, 10], [200, 10], [200, 50], [10, 50]], confidence=0.99),
        OcrResult(text="Body text", bbox=[[10, 80], [400, 80], [400, 120], [10, 120]], confidence=0.95),
    ]
    vision_result = VisionResult(
        layout_type="title_and_content",
        background_color="#FFFFFF",
        elements=[
            VisionElement(type="text", role="title", style_hint="large_bold", color="#000000"),
            VisionElement(type="text", role="body", style_hint="normal", color="#333333"),
        ],
    )
    merged = merge_ocr_and_vision(ocr_results, vision_result, 800, 600, 13.33, 7.5)
    assert len(merged) >= 2
    text_elements = [e for e in merged if e.type == "text"]
    assert text_elements[0].content == "Title"
    assert text_elements[0].role == "title"
    assert text_elements[1].content == "Body text"
    assert text_elements[1].role == "body"


def test_merge_ocr_only():
    ocr_results = [
        OcrResult(text="Hello", bbox=[[10, 10], [100, 10], [100, 40], [10, 40]], confidence=0.99),
    ]
    vision_result = VisionResult()  # empty
    merged = merge_ocr_and_vision(ocr_results, vision_result, 800, 600, 13.33, 7.5)
    assert len(merged) == 1
    assert merged[0].content == "Hello"


def test_infer_heuristic_style_title():
    style = infer_heuristic_style("title", 7.5)
    assert style.bold is True
    assert style.font_size is not None
    assert style.font_size > 20


def test_infer_heuristic_style_body():
    style = infer_heuristic_style("body", 7.5)
    assert style.bold is False


def test_merge_with_extra_vision_elements():
    ocr_results = [
        OcrResult(text="Title", bbox=[[10, 10], [200, 10], [200, 50], [10, 50]], confidence=0.99),
    ]
    vision_result = VisionResult(
        elements=[
            VisionElement(type="text", role="title", style_hint="large_bold", color="#000000"),
            VisionElement(type="shape", shape_type="rect", role="accent_bar", fill_color="#4361EE"),
        ],
    )
    merged = merge_ocr_and_vision(ocr_results, vision_result, 800, 600, 13.33, 7.5)
    assert len(merged) == 2
    types = [e.type for e in merged]
    assert "text" in types
    assert "shape" in types
```

- [ ] **Step 2: Run test to verify it fails**

```bash
.venv/Scripts/python.exe -m pytest tests/test_merge.py -v
```
Expected: FAIL

- [ ] **Step 3: Implement merge module**

`src/pipeline/merge.py`:
```python
from __future__ import annotations

import logging
from typing import Union

from src.models.schema import (
    OcrResult,
    VisionResult,
    VisionElement,
    TextElement,
    ShapeElement,
    SlideElement,
    BBox,
    TextStyle,
)
from src.utils.image import sample_dominant_color

logger = logging.getLogger(__name__)


def infer_heuristic_style(role: str, slide_height_in: float) -> TextStyle:
    """Infer text style from role using heuristic rules."""
    rules = {
        "title": {"font_size_pct": 0.05, "bold": True},
        "subtitle": {"font_size_pct": 0.03, "bold": True},
        "body": {"font_size_pct": 0.02, "bold": False},
        "list_item": {"font_size_pct": 0.02, "bold": False},
        "note": {"font_size_pct": 0.015, "bold": False},
        "page_number": {"font_size_pct": 0.012, "bold": False},
        "caption": {"font_size_pct": 0.015, "bold": False},
    }
    rule = rules.get(role, rules["body"])
    font_size = int(slide_height_in * 72 * rule["font_size_pct"])  # convert to pt

    return TextStyle(
        font_size=font_size,
        bold=rule["bold"],
    )


def _style_from_vision(elem: VisionElement, slide_height_in: float) -> TextStyle:
    """Create TextStyle from Vision LLM element info + heuristic fallback."""
    base = infer_heuristic_style(elem.role or "body", slide_height_in)

    # Override with LLM hints
    if elem.style_hint:
        if "bold" in elem.style_hint:
            base.bold = True
        if "large" in elem.style_hint:
            base.font_size = int(slide_height_in * 72 * 0.05)
        elif "medium" in elem.style_hint:
            base.font_size = int(slide_height_in * 72 * 0.03)
        elif "small" in elem.style_hint:
            base.font_size = int(slide_height_in * 72 * 0.015)

    if elem.color:
        base.color = elem.color

    return base


def _ocr_bbox_to_bbox(bbox: list[list[int]]) -> BBox:
    """Convert OCR 4-corner bbox to BBox (x, y, width, height)."""
    xs = [c[0] for c in bbox]
    ys = [c[1] for c in bbox]
    return BBox(
        x=min(xs),
        y=min(ys),
        width=max(xs) - min(xs),
        height=max(ys) - min(ys),
    )


def merge_ocr_and_vision(
    ocr_results: list[OcrResult],
    vision_result: VisionResult,
    image_width: int,
    image_height: int,
    slide_width: float,
    slide_height: float,
    image=None,  # PIL Image for color sampling (optional)
) -> list[SlideElement]:
    """Merge OCR precise coordinates with Vision LLM semantic understanding.

    Args:
        ocr_results: Text blocks from PaddleOCR.
        vision_result: Semantic info from Vision LLM.
        image_width, image_height: Original image dimensions in pixels.
        slide_width, slide_height: Target slide dimensions in inches.
        image: Optional PIL Image for color sampling fallback.

    Returns:
        List of SlideElement (TextElement, ShapeElement, ImageElement).
    """
    elements: list[SlideElement] = []

    # Separate text and non-text vision elements
    vision_text = [e for e in vision_result.elements if e.type == "text"]
    vision_shapes = [e for e in vision_result.elements if e.type == "shape"]
    vision_images = [e for e in vision_result.elements if e.type == "image"]

    # Merge text: align OCR boxes with vision text elements by order
    ocr_sorted = sorted(ocr_results, key=lambda o: (_ocr_bbox_to_bbox(o.bbox).y, _ocr_bbox_to_bbox(o.bbox).x))

    for i, ocr in enumerate(ocr_sorted):
        bbox = _ocr_bbox_to_bbox(ocr.bbox)

        # Try to find matching vision element
        vision_elem = vision_text[i] if i < len(vision_text) else None

        if vision_elem:
            style = _style_from_vision(vision_elem, slide_height)
            role = vision_elem.role
        else:
            # Fallback: infer role from position (top of slide = title)
            y_ratio = bbox.y / image_height if image_height else 0
            if y_ratio < 0.15:
                role = "title"
            elif y_ratio < 0.25:
                role = "subtitle"
            else:
                role = "body"
            style = infer_heuristic_style(role, slide_height)

            # Sample color from image if available and no color set
            if not style.color and image is not None:
                try:
                    style.color = sample_dominant_color(
                        image, bbox.x, bbox.y, bbox.width, bbox.height
                    )
                except Exception:
                    style.color = "#333333"

        style.font_name = "微软雅黑"  # Default CJK font

        elements.append(TextElement(
            content=ocr.text,
            bbox=bbox,
            style=style,
            role=role,
            confidence=ocr.confidence,
        ))

    # Add shape elements from vision (no OCR for shapes)
    for vshape in vision_shapes:
        # Estimate position: use proportional layout based on layout_type
        # Shapes get approximate positions; exact coords require layout detection
        bbox = _estimate_shape_bbox(
            vshape, len(vision_shapes), vision_result.layout_type,
            image_width, image_height
        )
        elements.append(ShapeElement(
            shape_type=vshape.shape_type or "rect",
            bbox=bbox,
            fill_color=vshape.fill_color,
            role=vshape.role,
        ))

    # Add image elements from vision
    for vimg in vision_images:
        bbox = _estimate_image_bbox(
            vimg, len(vision_images), vision_result.layout_type,
            image_width, image_height,
        )
        elements.append(ImageElement(
            bbox=bbox,
            source=f"extracted_region_{len(elements)}.png",
        ))

    # Set background color from vision result
    # (returned via SlideAnalysis, not as a SlideElement)

    return elements


def _estimate_shape_bbox(
    vshape: VisionElement,
    shape_index: int,
    total_shapes: int,
    layout_type: str,
    img_w: int,
    img_h: int,
) -> BBox:
    """Estimate bounding box for a shape from vision-only data."""
    # Common patterns based on role
    if vshape.role == "accent_bar":
        # Typically a thin colored bar at top or left
        return BBox(x=0, y=0, width=img_w, height=max(8, img_h // 80))
    elif vshape.role == "background_fill":
        return BBox(x=0, y=0, width=img_w, height=img_h)
    elif vshape.role == "divider":
        y = img_h // 2
        return BBox(x=img_w // 10, y=y, width=img_w * 8 // 10, height=2)
    elif vshape.role == "container":
        # Estimate based on index
        margin = img_w // 10
        w = img_w - 2 * margin
        h = img_h // 3
        y = img_h // 4 + shape_index * (h + 10)
        return BBox(x=margin, y=y, width=w, height=h)
    else:
        # Default: a moderate box
        margin = img_w // 10
        return BBox(x=margin, y=margin, width=img_w - 2 * margin, height=img_h - 2 * margin)


def _estimate_image_bbox(
    vimg: VisionElement,
    img_index: int,
    layout_type: str,
    img_w: int,
    img_h: int,
) -> BBox:
    """Estimate bounding box for an image/icon from vision-only data."""
    # Default: right half of slide, vertically centered
    w = img_w // 3
    h = img_h // 2
    x = img_w * 2 // 3
    y = img_h // 4
    return BBox(x=x, y=y, width=w, height=h)
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
.venv/Scripts/python.exe -m pytest tests/test_merge.py -v
```
Expected: 5 passed

- [ ] **Step 5: Commit**

```bash
git add src/pipeline/merge.py tests/test_merge.py
git commit -m "feat: add OCR + Vision merge module"
```

---

### Task 7: PPTX Generator Module

**Files:**
- Create: `src/pipeline/generator.py`
- Create: `tests/test_generator.py`

- [ ] **Step 1: Write failing test for generator module**

`tests/test_generator.py`:
```python
import os
import tempfile
from src.models.schema import (
    TextElement, ShapeElement, ImageElement, SlideAnalysis,
    BBox, TextStyle,
)
from src.pipeline.generator import PptxGenerator


def _make_analysis() -> SlideAnalysis:
    return SlideAnalysis(
        image_size={"width": 1920, "height": 1080},
        elements=[
            TextElement(
                content="Title Text",
                bbox=BBox(x=100, y=50, width=800, height=80),
                style=TextStyle(font_name="Arial", font_size=36, bold=True, color="#1A1A2E"),
                role="title",
            ),
            ShapeElement(
                type="shape",
                shape_type="rect",
                bbox=BBox(x=0, y=0, width=1920, height=10),
                fill_color="#4361EE",
                role="accent_bar",
            ),
        ],
        background_color="#FFFFFF",
    )


def test_generator_creates_pptx():
    analysis = _make_analysis()
    gen = PptxGenerator(slide_width=13.33, slide_height=7.5)
    with tempfile.TemporaryDirectory() as tmpdir:
        out_path = os.path.join(tmpdir, "test.pptx")
        result = gen.generate(analysis, out_path)
        assert os.path.exists(result)
        assert result.endswith(".pptx")


def test_generator_count_elements():
    analysis = _make_analysis()
    gen = PptxGenerator(slide_width=13.33, slide_height=7.5)
    with tempfile.TemporaryDirectory() as tmpdir:
        out_path = os.path.join(tmpdir, "test.pptx")
        result = gen.generate(analysis, out_path)
        counts = gen.count_elements(analysis)
        assert counts["text"] == 1
        assert counts["shape"] == 1


def test_generator_sets_background():
    analysis = _make_analysis()
    gen = PptxGenerator(slide_width=13.33, slide_height=7.5)
    with tempfile.TemporaryDirectory() as tmpdir:
        out_path = os.path.join(tmpdir, "test.pptx")
        gen.generate(analysis, out_path)
        # Verify the file was created and is non-empty
        assert os.path.getsize(out_path) > 0
```

- [ ] **Step 2: Run test to verify it fails**

```bash
.venv/Scripts/python.exe -m pytest tests/test_generator.py -v
```
Expected: FAIL

- [ ] **Step 3: Implement generator module**

`src/pipeline/generator.py`:
```python
from __future__ import annotations

import logging
import os
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor

from src.models.schema import (
    SlideAnalysis,
    TextElement,
    ShapeElement,
    ImageElement,
    SlideElement,
)
from src.utils.coord import px_to_inches, inches_to_emu

logger = logging.getLogger(__name__)


class PptxGenerator:
    """Generate editable .pptx files from SlideAnalysis data."""

    def __init__(self, slide_width: float = 13.33, slide_height: float = 7.5):
        self.slide_width = slide_width
        self.slide_height = slide_height

    def generate(self, analysis: SlideAnalysis, output_path: str) -> str:
        """Generate a .pptx file from a SlideAnalysis.

        Args:
            analysis: Structured slide data from the merge step.
            output_path: Where to save the .pptx file.

        Returns:
            The output path of the generated file.
        """
        prs = Presentation()
        prs.slide_width = Inches(self.slide_width)
        prs.slide_height = Inches(self.slide_height)

        # Use blank layout
        blank_layout = prs.slide_layouts[6]  # Blank layout
        slide = prs.slides.add_slide(blank_layout)

        img_w = analysis.image_size["width"]
        img_h = analysis.image_size["height"]
        scale_x = img_w / self.slide_width
        scale_y = img_h / self.slide_height

        # Set background color
        if analysis.background_color:
            self._set_background(slide, analysis.background_color)

        # Add elements (shapes first as background, then text on top)
        shape_elements = [e for e in analysis.elements if isinstance(e, ShapeElement)]
        image_elements = [e for e in analysis.elements if isinstance(e, ImageElement)]
        text_elements = [e for e in analysis.elements if isinstance(e, TextElement)]

        for elem in shape_elements:
            self._add_shape(slide, elem, scale_x, scale_y)

        for elem in image_elements:
            self._add_image(slide, elem, scale_x, scale_y)

        for elem in text_elements:
            self._add_text(slide, elem, scale_x, scale_y)

        # Ensure output directory exists
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        prs.save(output_path)
        return output_path

    def generate_multi(
        self, analyses: list[SlideAnalysis], output_path: str
    ) -> str:
        """Generate a single .pptx with multiple slides.

        Args:
            analyses: List of SlideAnalysis, one per slide.
            output_path: Where to save the merged .pptx.

        Returns:
            The output path.
        """
        prs = Presentation()
        prs.slide_width = Inches(self.slide_width)
        prs.slide_height = Inches(self.slide_height)
        blank_layout = prs.slide_layouts[6]

        for analysis in analyses:
            slide = prs.slides.add_slide(blank_layout)
            img_w = analysis.image_size["width"]
            img_h = analysis.image_size["height"]
            scale_x = img_w / self.slide_width
            scale_y = img_h / self.slide_height

            if analysis.background_color:
                self._set_background(slide, analysis.background_color)

            for elem in analysis.elements:
                if isinstance(elem, ShapeElement):
                    self._add_shape(slide, elem, scale_x, scale_y)
                elif isinstance(elem, ImageElement):
                    self._add_image(slide, elem, scale_x, scale_y)
                elif isinstance(elem, TextElement):
                    self._add_text(slide, elem, scale_x, scale_y)

        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        prs.save(output_path)
        return output_path

    def count_elements(self, analysis: SlideAnalysis) -> dict[str, int]:
        """Count elements by type in a SlideAnalysis."""
        counts = {"text": 0, "shape": 0, "image": 0}
        for elem in analysis.elements:
            if isinstance(elem, TextElement):
                counts["text"] += 1
            elif isinstance(elem, ShapeElement):
                counts["shape"] += 1
            elif isinstance(elem, ImageElement):
                counts["image"] += 1
        return counts

    def _set_background(self, slide, color_hex: str):
        """Set slide background to a solid color."""
        try:
            background = slide.background
            fill = background.fill
            fill.solid()
            fill.fore_color.rgb = self._parse_color(color_hex)
        except Exception as e:
            logger.warning(f"Failed to set background color: {e}")

    def _add_text(
        self, slide, elem: TextElement, scale_x: float, scale_y: float
    ):
        """Add a text box to the slide."""
        left = Inches(px_to_inches(elem.bbox.x, scale_x))
        top = Inches(px_to_inches(elem.bbox.y, scale_y))
        width = Inches(px_to_inches(elem.bbox.width, scale_x))
        height = Inches(px_to_inches(elem.bbox.height, scale_y))

        txbox = slide.shapes.add_textbox(left, top, width, height)
        tf = txbox.text_frame
        tf.word_wrap = True

        p = tf.paragraphs[0]
        p.text = elem.content

        # Apply styling
        if p.runs:
            run = p.runs[0]
            if elem.style.font_size:
                run.font.size = Pt(elem.style.font_size)
            run.font.bold = elem.style.bold
            run.font.italic = elem.style.italic
            if elem.style.font_name:
                run.font.name = elem.style.font_name
            if elem.style.color:
                try:
                    run.font.color.rgb = self._parse_color(elem.style.color)
                except Exception:
                    pass

            # Alignment
            from pptx.enum.text import PP_ALIGN
            align_map = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}
            p.alignment = align_map.get(elem.style.alignment, PP_ALIGN.LEFT)

    def _add_shape(
        self, slide, elem: ShapeElement, scale_x: float, scale_y: float
    ):
        """Add a shape to the slide."""
        shape_map = {
            "rect": MSO_SHAPE.RECTANGLE,
            "oval": MSO_SHAPE.OVAL,
            "round_rect": MSO_SHAPE.ROUNDED_RECTANGLE,
            "triangle": MSO_SHAPE.ISOSCELES_TRIANGLE,
        }
        shape_type = shape_map.get(elem.shape_type, MSO_SHAPE.RECTANGLE)

        left = Inches(px_to_inches(elem.bbox.x, scale_x))
        top = Inches(px_to_inches(elem.bbox.y, scale_y))
        width = Inches(px_to_inches(elem.bbox.width, scale_x))
        height = Inches(px_to_inches(elem.bbox.height, scale_y))

        shape = slide.shapes.add_shape(shape_type, left, top, width, height)

        if elem.fill_color:
            try:
                shape.fill.solid()
                shape.fill.fore_color.rgb = self._parse_color(elem.fill_color)
            except Exception:
                pass
        else:
            shape.fill.background()  # No fill

        if elem.border_color:
            try:
                shape.line.fill.solid()
                shape.line.fill.fore_color.rgb = self._parse_color(elem.border_color)
            except Exception:
                pass
        else:
            shape.line.fill.background()  # No line

    def _add_image(
        self, slide, elem: ImageElement, scale_x: float, scale_y: float
    ):
        """Add an image to the slide if the source file exists."""
        if not os.path.exists(elem.source):
            logger.warning(f"Image source not found: {elem.source}")
            return

        left = Inches(px_to_inches(elem.bbox.x, scale_x))
        top = Inches(px_to_inches(elem.bbox.y, scale_y))
        width = Inches(px_to_inches(elem.bbox.width, scale_x))
        height = Inches(px_to_inches(elem.bbox.height, scale_y))

        try:
            slide.shapes.add_picture(elem.source, left, top, width, height)
        except Exception as e:
            logger.warning(f"Failed to add image {elem.source}: {e}")

    @staticmethod
    def _parse_color(color_hex: str) -> RGBColor:
        """Parse hex color string like '#1A1A2E' to RGBColor."""
        color_hex = color_hex.lstrip("#")
        return RGBColor(
            int(color_hex[0:2], 16),
            int(color_hex[2:4], 16),
            int(color_hex[4:6], 16),
        )
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
.venv/Scripts/python.exe -m pytest tests/test_generator.py -v
```
Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
git add src/pipeline/generator.py tests/test_generator.py
git commit -m "feat: add PPTX generator module"
```

---

### Task 8: Pipeline Engine (Orchestration)

**Files:**
- Create: `src/pipeline/engine.py`
- Create: `tests/test_engine.py`

- [ ] **Step 1: Write failing test for engine**

`tests/test_engine.py`:
```python
import os
import tempfile
from PIL import Image, ImageDraw, ImageFont
from src.pipeline.engine import PipelineEngine


def _create_test_image(path: str):
    """Create a simple test slide image."""
    img = Image.new("RGB", (800, 600), "white")
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 36)
    except OSError:
        font = ImageFont.load_default()
    draw.text((50, 30), "Test Title", fill="black", font=font)
    draw.text((50, 100), "Body text here", fill="gray", font=font)
    img.save(path)


def test_engine_analyze():
    engine = PipelineEngine(vision_model="none", lang="en")
    with tempfile.TemporaryDirectory() as tmpdir:
        img_path = os.path.join(tmpdir, "test.png")
        _create_test_image(img_path)
        result = engine.analyze(img_path)
        assert result.image_size["width"] == 800
        assert result.image_size["height"] == 600
        assert len(result.elements) > 0


def test_engine_convert():
    engine = PipelineEngine(vision_model="none", lang="en")
    with tempfile.TemporaryDirectory() as tmpdir:
        img_path = os.path.join(tmpdir, "test.png")
        _create_test_image(img_path)
        out_path = os.path.join(tmpdir, "test.pptx")
        result = engine.convert(img_path, out_path)
        assert os.path.exists(result.output_path)
        assert result.status == "success"


def test_engine_batch():
    engine = PipelineEngine(vision_model="none", lang="en")
    with tempfile.TemporaryDirectory() as tmpdir:
        for i in range(3):
            _create_test_image(os.path.join(tmpdir, f"slide{i}.png"))

        out_dir = os.path.join(tmpdir, "output")
        result = engine.batch_convert(tmpdir, out_dir, merge_to_one=True)
        assert result.total_slides == 3
        assert os.path.exists(result.output_path)
```

- [ ] **Step 2: Run test to verify it fails**

```bash
.venv/Scripts/python.exe -m pytest tests/test_engine.py -v
```
Expected: FAIL

- [ ] **Step 3: Implement pipeline engine**

`src/pipeline/engine.py`:
```python
from __future__ import annotations

import glob
import logging
import os
from pathlib import Path

from PIL import Image

from src.models.schema import (
    SlideAnalysis,
    PptxOutput,
    BatchResult,
)
from src.pipeline.ocr import OcrExtractor
from src.pipeline.vision import VisionAnalyzer
from src.pipeline.merge import merge_ocr_and_vision
from src.pipeline.generator import PptxGenerator
from src.utils.config import (
    DEFAULT_VISION_MODEL,
    PADDLE_OCR_LANG,
    PADDLE_USE_GPU,
    DEFAULT_SLIDE_WIDTH,
    DEFAULT_SLIDE_HEIGHT,
)

logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}


class PipelineEngine:
    """Orchestrates the full OCR → Vision → Merge → PPTX pipeline."""

    def __init__(
        self,
        vision_model: str | None = None,
        lang: str | None = None,
        use_gpu: bool | None = None,
        slide_width: float | None = None,
        slide_height: float | None = None,
    ):
        self.vision_model = vision_model or DEFAULT_VISION_MODEL
        self.lang = lang or PADDLE_OCR_LANG
        self.use_gpu = use_gpu if use_gpu is not None else PADDLE_USE_GPU
        self.slide_width = slide_width or DEFAULT_SLIDE_WIDTH
        self.slide_height = slide_height or DEFAULT_SLIDE_HEIGHT

        self._ocr = OcrExtractor(lang=self.lang, use_gpu=self.use_gpu)
        self._vision = VisionAnalyzer(model=self.vision_model)
        self._generator = PptxGenerator(
            slide_width=self.slide_width, slide_height=self.slide_height
        )

    def analyze(self, image_path: str) -> SlideAnalysis:
        """Run the analysis pipeline: OCR + Vision + Merge.

        Args:
            image_path: Absolute path to the slide image.

        Returns:
            SlideAnalysis with all extracted elements.
        """
        if not Path(image_path).exists():
            raise FileNotFoundError(f"Image not found: {image_path}")

        # Load image for metadata and color sampling
        img = Image.open(image_path)
        img_w, img_h = img.size

        # Step 1: OCR
        logger.info(f"Running OCR on {image_path}")
        ocr_results = self._ocr.run(image_path)
        logger.info(f"OCR found {len(ocr_results)} text blocks")

        # Step 2: Vision LLM
        logger.info(f"Running Vision analysis ({self.vision_model})")
        vision_result = self._vision.analyze(image_path)
        logger.info(f"Vision found {len(vision_result.elements)} elements")

        # Step 3: Merge
        logger.info("Merging OCR + Vision results")
        elements = merge_ocr_and_vision(
            ocr_results=ocr_results,
            vision_result=vision_result,
            image_width=img_w,
            image_height=img_h,
            slide_width=self.slide_width,
            slide_height=self.slide_height,
            image=img,
        )

        # Extract background color from vision or sample from image corners
        bg_color = vision_result.background_color
        if not bg_color:
            from src.utils.image import sample_dominant_color
            bg_color = sample_dominant_color(img, 0, 0, 50, 50)

        return SlideAnalysis(
            image_size={"width": img_w, "height": img_h},
            elements=elements,
            background_color=bg_color,
        )

    def convert(self, image_path: str, output_path: str | None = None) -> PptxOutput:
        """Full pipeline: analyze + generate PPTX.

        Args:
            image_path: Path to the slide image.
            output_path: Where to save the .pptx. Defaults to same dir.

        Returns:
            PptxOutput with result status.
        """
        if not output_path:
            base = Path(image_path).stem
            output_path = str(Path(image_path).parent / f"{base}.pptx")

        try:
            analysis = self.analyze(image_path)
            self._generator.generate(analysis, output_path)
            counts = self._generator.count_elements(analysis)
            return PptxOutput(
                output_path=output_path,
                elements_count=counts,
                status="success",
            )
        except Exception as e:
            logger.error(f"Conversion failed for {image_path}: {e}")
            return PptxOutput(
                output_path=output_path,
                elements_count={"text": 0, "shape": 0, "image": 0},
                status="error",
                error=str(e),
            )

    def batch_convert(
        self,
        input_dir: str,
        output_dir: str | None = None,
        merge_to_one: bool = True,
    ) -> BatchResult:
        """Batch convert all slide images in a directory.

        Args:
            input_dir: Directory containing slide images.
            output_dir: Output directory. Defaults to input_dir/output/.
            merge_to_one: Merge all slides into one .pptx file.

        Returns:
            BatchResult with per-image results and merged output path.
        """
        if not output_dir:
            output_dir = str(Path(input_dir) / "output")
        os.makedirs(output_dir, exist_ok=True)

        # Find all image files
        image_files = []
        for ext in SUPPORTED_EXTENSIONS:
            image_files.extend(glob.glob(os.path.join(input_dir, f"*{ext}")))
            image_files.extend(glob.glob(os.path.join(input_dir, f"*{ext.upper()}")))
        image_files.sort()

        if not image_files:
            return BatchResult(
                output_path="",
                total_slides=0,
                results=[],
            )

        results: list[PptxOutput] = []
        analyses: list[SlideAnalysis] = []

        for img_path in image_files:
            logger.info(f"Processing {img_path}")
            out_path = os.path.join(
                output_dir, f"{Path(img_path).stem}.pptx"
            )
            result = self.convert(img_path, out_path)
            results.append(result)

            if merge_to_one and result.status == "success":
                try:
                    analysis = self.analyze(img_path)
                    analyses.append(analysis)
                except Exception:
                    pass

        # Merge into single PPTX if requested
        merged_path = ""
        if merge_to_one and analyses:
            merged_path = os.path.join(output_dir, "merged.pptx")
            try:
                self._generator.generate_multi(analyses, merged_path)
            except Exception as e:
                logger.error(f"Failed to merge PPTX: {e}")
                merged_path = ""

        return BatchResult(
            output_path=merged_path,
            total_slides=len(image_files),
            results=results,
        )
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
.venv/Scripts/python.exe -m pytest tests/test_engine.py -v
```
Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
git add src/pipeline/engine.py tests/test_engine.py
git commit -m "feat: add pipeline engine orchestration"
```

---

### Task 9: MCP Server (Tool Registration)

**Files:**
- Create: `src/server.py`
- Create: `tests/test_server.py`

- [ ] **Step 1: Write failing test for server tools**

`tests/test_server.py`:
```python
import os
import tempfile
from PIL import Image, ImageDraw, ImageFont


def _create_test_image(path: str):
    img = Image.new("RGB", (800, 600), "white")
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 36)
    except OSError:
        font = ImageFont.load_default()
    draw.text((50, 30), "Test Title", fill="black", font=font)
    img.save(path)


def test_analyze_slide_tool():
    from src.server import analyze_slide
    with tempfile.TemporaryDirectory() as tmpdir:
        img_path = os.path.join(tmpdir, "test.png")
        _create_test_image(img_path)
        result = analyze_slide(image_path=img_path, vision_model="none", lang="en")
        assert "elements" in result
        assert "image_size" in result


def test_image_to_pptx_tool():
    from src.server import image_to_pptx
    with tempfile.TemporaryDirectory() as tmpdir:
        img_path = os.path.join(tmpdir, "test.png")
        _create_test_image(img_path)
        out_path = os.path.join(tmpdir, "test.pptx")
        result = image_to_pptx(
            image_path=img_path, output_path=out_path, vision_model="none", lang="en"
        )
        assert result["status"] == "success"
        assert os.path.exists(out_path)


def test_batch_convert_tool():
    from src.server import batch_convert
    with tempfile.TemporaryDirectory() as tmpdir:
        for i in range(2):
            _create_test_image(os.path.join(tmpdir, f"slide{i}.png"))
        out_dir = os.path.join(tmpdir, "output")
        result = batch_convert(
            input_dir=tmpdir, output_dir=out_dir, vision_model="none", lang="en", merge_to_one=True
        )
        assert result["total_slides"] == 2
```

- [ ] **Step 2: Run test to verify it fails**

```bash
.venv/Scripts/python.exe -m pytest tests/test_server.py -v
```
Expected: FAIL

- [ ] **Step 3: Implement MCP server**

`src/server.py`:
```python
from __future__ import annotations

from fastmcp import FastMCP

from src.pipeline.engine import PipelineEngine

mcp = FastMCP(
    "ppt-image-to-pptx",
    instructions="Convert PPT slide images into editable .pptx files. Use analyze_slide to inspect an image, image_to_pptx for single conversion, or batch_convert for folders.",
)


@mcp.tool
def analyze_slide(
    image_path: str,
    vision_model: str = "",
    lang: str = "ch",
) -> dict:
    """Analyze a PPT slide image and return structured layout data.

    Args:
        image_path: Absolute path to the slide image (PNG/JPG/BMP).
        vision_model: Vision LLM to use: claude, openai, qwen, or none. Defaults to config.
        lang: OCR language: ch, en, or ch_en. Defaults to ch.
    """
    model = vision_model or None
    engine = PipelineEngine(vision_model=model, lang=lang)
    analysis = engine.analyze(image_path)
    return analysis.model_dump()


@mcp.tool
def image_to_pptx(
    image_path: str,
    output_path: str = "",
    vision_model: str = "",
    lang: str = "ch",
    slide_width: float = 0,
    slide_height: float = 0,
) -> dict:
    """Convert a single PPT slide image to an editable .pptx file.

    Args:
        image_path: Absolute path to the slide image (PNG/JPG/BMP).
        output_path: Output .pptx path. Defaults to same directory with .pptx extension.
        vision_model: Vision LLM to use: claude, openai, qwen, or none.
        lang: OCR language: ch, en, or ch_en. Defaults to ch.
        slide_width: Slide width in inches. Defaults to 13.33 (16:9).
        slide_height: Slide height in inches. Defaults to 7.5 (16:9).
    """
    kwargs = {}
    if vision_model:
        kwargs["vision_model"] = vision_model
    if lang:
        kwargs["lang"] = lang
    if slide_width:
        kwargs["slide_width"] = slide_width
    if slide_height:
        kwargs["slide_height"] = slide_height

    engine = PipelineEngine(**kwargs)
    out = output_path or None
    result = engine.convert(image_path, out)
    return result.model_dump()


@mcp.tool
def batch_convert(
    input_dir: str,
    output_dir: str = "",
    vision_model: str = "",
    lang: str = "ch",
    merge_to_one: bool = True,
    slide_width: float = 0,
    slide_height: float = 0,
) -> dict:
    """Batch convert all slide images in a folder to editable .pptx files.

    Args:
        input_dir: Directory containing slide images.
        output_dir: Output directory. Defaults to input_dir/output/.
        vision_model: Vision LLM to use: claude, openai, qwen, or none.
        lang: OCR language: ch, en, or ch_en. Defaults to ch.
        merge_to_one: Merge all slides into one .pptx file. Defaults to True.
        slide_width: Slide width in inches. Defaults to 13.33.
        slide_height: Slide height in inches. Defaults to 7.5.
    """
    kwargs = {}
    if vision_model:
        kwargs["vision_model"] = vision_model
    if lang:
        kwargs["lang"] = lang
    if slide_width:
        kwargs["slide_width"] = slide_width
    if slide_height:
        kwargs["slide_height"] = slide_height

    engine = PipelineEngine(**kwargs)
    out_dir = output_dir or None
    result = engine.batch_convert(input_dir, out_dir, merge_to_one=merge_to_one)
    return result.model_dump()


if __name__ == "__main__":
    mcp.run()
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
.venv/Scripts/python.exe -m pytest tests/test_server.py -v
```
Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
git add src/server.py tests/test_server.py
git commit -m "feat: add MCP Server with tool registration"
```

---

### Task 10: MCP Registration and End-to-End Test

**Files:**
- Modify: `~/.claude/settings.json`
- Create: `tests/test_e2e.py`

- [ ] **Step 1: Write end-to-end test using the real sample image**

`tests/test_e2e.py`:
```python
import os
import tempfile

import pytest

# Skip if no real image available
SAMPLE_IMAGE = os.path.join(
    os.path.dirname(__file__), "..", "ChatGPT Image 2026年4月24日 18_46_48.png"
)


@pytest.mark.skipif(not os.path.exists(SAMPLE_IMAGE), reason="Sample image not found")
def test_e2e_convert_real_image():
    """Full pipeline test on the real sample PPT image."""
    from src.pipeline.engine import PipelineEngine

    engine = PipelineEngine(vision_model="none", lang="ch")
    with tempfile.TemporaryDirectory() as tmpdir:
        out_path = os.path.join(tmpdir, "output.pptx")
        result = engine.convert(SAMPLE_IMAGE, out_path)
        assert result.status == "success"
        assert os.path.exists(result.output_path)
        assert os.path.getsize(result.output_path) > 0
        # Should have found text elements
        assert result.elements_count["text"] > 0


@pytest.mark.skipif(not os.path.exists(SAMPLE_IMAGE), reason="Sample image not found")
def test_e2e_analyze_real_image():
    """Analysis test on real sample image."""
    from src.pipeline.engine import PipelineEngine

    engine = PipelineEngine(vision_model="none", lang="ch")
    analysis = engine.analyze(SAMPLE_IMAGE)
    assert analysis.image_size["width"] > 0
    assert len(analysis.elements) > 0
    # Should find text elements
    text_elems = [e for e in analysis.elements if e.type == "text"]
    assert len(text_elems) > 0
```

- [ ] **Step 2: Run e2e test**

```bash
.venv/Scripts/python.exe -m pytest tests/test_e2e.py -v
```
Expected: 2 passed (or skipped if image not found)

- [ ] **Step 3: Register MCP Server in Claude Code settings**

Find the user's Claude Code settings file and add the server configuration:

```json
{
    "mcpServers": {
        "ppt-image-to-pptx": {
            "command": "D:/Users/zhang.yan160/Desktop/PPTSKI/.venv/Scripts/python.exe",
            "args": ["-m", "src.server"],
            "cwd": "D:/Users/zhang.yan160/Desktop/PPTSKI"
        }
    }
}
```

- [ ] **Step 4: Verify MCP Server starts correctly**

```bash
cd D:/Users/zhang.yan160/Desktop/PPTSKI
.venv/Scripts/python.exe -m src.server
```
Expected: Server starts in stdio mode (no error output)

- [ ] **Step 5: Run all tests**

```bash
.venv/Scripts/python.exe -m pytest tests/ -v
```
Expected: All tests pass

- [ ] **Step 6: Commit**

```bash
git add tests/test_e2e.py
git commit -m "feat: add e2e tests and MCP server registration"
```

---

## Self-Review

**1. Spec coverage:**
- ✅ 3 MCP tools (analyze_slide, image_to_pptx, batch_convert) → Task 9
- ✅ PaddleOCR with box merging → Task 4
- ✅ Vision LLM multi-model routing → Task 5
- ✅ OCR + Vision merge → Task 6
- ✅ python-pptx generation → Task 7
- ✅ Pipeline orchestration → Task 8
- ✅ Config / env vars → Task 3
- ✅ Error handling (try/except with fallbacks in each module) → Tasks 4-8
- ✅ Batch processing with merge → Task 8
- ✅ Coordinate conversion → Task 3

**2. Placeholder scan:** No TBD, TODO, or vague steps found.

**3. Type consistency:** All model types defined in Task 2 are used consistently in Tasks 4-9. Method names match across tasks (e.g., `engine.analyze()`, `engine.convert()`, `engine.batch_convert()`).
