from __future__ import annotations

import logging
from typing import Union

from ppt_image_to_pptx.models.schema import (
    OcrResult,
    VisionResult,
    VisionElement,
    TextElement,
    ShapeElement,
    SlideElement,
    BBox,
    TextStyle,
)
from ppt_image_to_pptx.utils.image import sample_dominant_color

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
    font_size = int(slide_height_in * 72 * rule["font_size_pct"])

    return TextStyle(
        font_size=font_size,
        bold=rule["bold"],
    )


def _style_from_vision(elem: VisionElement, slide_height_in: float) -> TextStyle:
    """Create TextStyle from Vision LLM element info + heuristic fallback."""
    base = infer_heuristic_style(elem.role or "body", slide_height_in)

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
    image=None,
) -> list[SlideElement]:
    """Merge OCR precise coordinates with Vision LLM semantic understanding."""
    elements: list[SlideElement] = []

    vision_text = [e for e in vision_result.elements if e.type == "text"]
    vision_shapes = [e for e in vision_result.elements if e.type == "shape"]
    vision_images = [e for e in vision_result.elements if e.type == "image"]

    ocr_sorted = sorted(ocr_results, key=lambda o: (_ocr_bbox_to_bbox(o.bbox).y, _ocr_bbox_to_bbox(o.bbox).x))

    for i, ocr in enumerate(ocr_sorted):
        bbox = _ocr_bbox_to_bbox(ocr.bbox)
        vision_elem = vision_text[i] if i < len(vision_text) else None

        if vision_elem:
            style = _style_from_vision(vision_elem, slide_height)
            role = vision_elem.role
        else:
            y_ratio = bbox.y / image_height if image_height else 0
            if y_ratio < 0.15:
                role = "title"
            elif y_ratio < 0.25:
                role = "subtitle"
            else:
                role = "body"
            style = infer_heuristic_style(role, slide_height)

            if not style.color and image is not None:
                try:
                    style.color = sample_dominant_color(
                        image, bbox.x, bbox.y, bbox.width, bbox.height
                    )
                except Exception:
                    style.color = "#333333"

        style.font_name = "微软雅黑"

        elements.append(TextElement(
            content=ocr.text,
            bbox=bbox,
            style=style,
            role=role,
            confidence=ocr.confidence,
        ))

    for si, vshape in enumerate(vision_shapes):
        bbox = _estimate_shape_bbox(
            vshape, si, len(vision_shapes), vision_result.layout_type,
            image_width, image_height
        )
        elements.append(ShapeElement(
            shape_type=vshape.shape_type or "rect",
            bbox=bbox,
            fill_color=vshape.fill_color,
            role=vshape.role,
        ))

    for vi, vimg in enumerate(vision_images):
        bbox = _estimate_image_bbox(
            vimg, vi, len(vision_images), vision_result.layout_type,
            image_width, image_height,
        )
        from ppt_image_to_pptx.models.schema import ImageElement
        elements.append(ImageElement(
            bbox=bbox,
            source=f"extracted_region_{len(elements)}.png",
        ))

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
    if vshape.role == "accent_bar":
        return BBox(x=0, y=0, width=img_w, height=max(8, img_h // 80))
    elif vshape.role == "background_fill":
        return BBox(x=0, y=0, width=img_w, height=img_h)
    elif vshape.role == "divider":
        y = img_h // 2
        return BBox(x=img_w // 10, y=y, width=img_w * 8 // 10, height=2)
    elif vshape.role == "container":
        margin = img_w // 10
        w = img_w - 2 * margin
        h = img_h // 3
        y = img_h // 4 + shape_index * (h + 10)
        return BBox(x=margin, y=y, width=w, height=h)
    else:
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
    w = img_w // 3
    h = img_h // 2
    x = img_w * 2 // 3
    y = img_h // 4
    return BBox(x=x, y=y, width=w, height=h)
