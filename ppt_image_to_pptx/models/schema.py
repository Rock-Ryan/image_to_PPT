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
