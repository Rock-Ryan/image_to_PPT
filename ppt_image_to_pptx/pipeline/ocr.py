from __future__ import annotations

import logging
from typing import Any

from ppt_image_to_pptx.models.schema import OcrResult

logger = logging.getLogger(__name__)


def merge_boxes_on_same_line(
    boxes: list[dict[str, Any]], y_threshold: int = 20
) -> list[dict[str, Any]]:
    """Merge OCR text boxes that are on the same horizontal line."""
    if not boxes:
        return []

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

    result = []
    for line in lines:
        if len(line) == 1:
            result.append(line[0])
            continue

        line.sort(key=x_left)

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
    """Wraps RapidOCR (PaddleOCR models via ONNX Runtime) for text detection and recognition.

    Falls back to PaddleOCR if RapidOCR is unavailable.
    """

    def __init__(self, lang: str = "ch", use_gpu: bool = False):
        self.lang = lang
        self.use_gpu = use_gpu
        self._ocr = None
        self._backend = None  # "rapid" or "paddle"

    def _init_ocr(self):
        """Lazy-load OCR engine. Prefers RapidOCR (no paddle DLL required)."""
        if self._ocr is not None:
            return

        # Try RapidOCR first (uses ONNX Runtime, no paddle DLL needed)
        try:
            from rapidocr_onnxruntime import RapidOCR
            self._ocr = RapidOCR()
            self._backend = "rapid"
            logger.info("Using RapidOCR backend")
            return
        except ImportError:
            logger.info("RapidOCR not available, trying PaddleOCR")
        except Exception as e:
            logger.warning(f"RapidOCR init failed: {e}, trying PaddleOCR")

        # Fallback to PaddleOCR
        try:
            from paddleocr import PaddleOCR
            self._ocr = PaddleOCR(lang=self.lang)
            self._backend = "paddle"
            logger.info("Using PaddleOCR backend")
        except Exception as e:
            logger.error(f"Failed to initialize any OCR engine: {e}")
            self._ocr = None

    def run(self, image_path: str) -> list[OcrResult]:
        """Run OCR on an image and return structured results."""
        try:
            self._init_ocr()
        except Exception as e:
            logger.error(f"Failed to initialize OCR: {e}")
            return []

        if self._ocr is None:
            return []

        try:
            if self._backend == "rapid":
                return self._run_rapid(image_path)
            else:
                return self._run_paddle(image_path)
        except Exception as e:
            logger.error(f"OCR failed on {image_path}: {e}")
            return []

    def _run_rapid(self, image_path: str) -> list[OcrResult]:
        """Run OCR using RapidOCR backend."""
        result, _ = self._ocr(image_path)
        if not result:
            return []

        boxes = []
        for bbox, text, confidence in result:
            boxes.append({
                "text": text,
                "bbox": [[int(c[0]), int(c[1])] for c in bbox],
                "confidence": float(confidence),
            })

        merged = merge_boxes_on_same_line(boxes)
        return [
            OcrResult(text=b["text"], bbox=b["bbox"], confidence=b["confidence"])
            for b in merged
        ]

    def _run_paddle(self, image_path: str) -> list[OcrResult]:
        """Run OCR using PaddleOCR backend."""
        raw_results = self._ocr.ocr(image_path, cls=True)
        if not raw_results or not raw_results[0]:
            return []

        boxes = []
        for line in raw_results[0]:
            bbox_coords = line[0]
            text = line[1][0]
            confidence = line[1][1]
            boxes.append({
                "text": text,
                "bbox": [[int(c[0]), int(c[1])] for c in bbox_coords],
                "confidence": confidence,
            })

        merged = merge_boxes_on_same_line(boxes)
        return [
            OcrResult(text=b["text"], bbox=b["bbox"], confidence=b["confidence"])
            for b in merged
        ]
