from __future__ import annotations

import glob
import logging
import os
from pathlib import Path

from PIL import Image

from ppt_image_to_pptx.models.schema import (
    SlideAnalysis,
    PptxOutput,
    BatchResult,
)
from ppt_image_to_pptx.pipeline.ocr import OcrExtractor
from ppt_image_to_pptx.pipeline.vision import VisionAnalyzer
from ppt_image_to_pptx.pipeline.merge import merge_ocr_and_vision
from ppt_image_to_pptx.pipeline.generator import PptxGenerator
from ppt_image_to_pptx.utils.config import (
    DEFAULT_VISION_MODEL,
    PADDLE_OCR_LANG,
    PADDLE_USE_GPU,
    DEFAULT_SLIDE_WIDTH,
    DEFAULT_SLIDE_HEIGHT,
)

logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".webp"}


class PipelineEngine:
    """Orchestrates the full OCR -> Vision -> Merge -> PPTX pipeline."""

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
        """Run the analysis pipeline: OCR + Vision + Merge."""
        if not Path(image_path).exists():
            raise FileNotFoundError(f"Image not found: {image_path}")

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

        bg_color = vision_result.background_color
        if not bg_color:
            from ppt_image_to_pptx.utils.image import sample_dominant_color
            bg_color = sample_dominant_color(img, 0, 0, 50, 50)

        return SlideAnalysis(
            image_size={"width": img_w, "height": img_h},
            elements=elements,
            background_color=bg_color,
        )

    def convert(self, image_path: str, output_path: str | None = None) -> PptxOutput:
        """Full pipeline: analyze + generate PPTX."""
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
        """Batch convert all slide images in a directory."""
        if not output_dir:
            output_dir = str(Path(input_dir) / "output")
        os.makedirs(output_dir, exist_ok=True)

        image_files = []
        for ext in SUPPORTED_EXTENSIONS:
            image_files.extend(glob.glob(os.path.join(input_dir, f"*{ext}")))
            image_files.extend(glob.glob(os.path.join(input_dir, f"*{ext.upper()}")))
        # Deduplicate (case-insensitive filesystems may match both patterns)
        image_files = sorted(set(image_files))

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
