from __future__ import annotations

import logging
import os
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor

from ppt_image_to_pptx.models.schema import (
    SlideAnalysis,
    TextElement,
    ShapeElement,
    ImageElement,
    SlideElement,
)
from ppt_image_to_pptx.utils.coord import px_to_inches, inches_to_emu

logger = logging.getLogger(__name__)


class PptxGenerator:
    """Generate editable .pptx files from SlideAnalysis data."""

    def __init__(self, slide_width: float = 13.33, slide_height: float = 7.5):
        self.slide_width = slide_width
        self.slide_height = slide_height

    def generate(self, analysis: SlideAnalysis, output_path: str) -> str:
        """Generate a .pptx file from a SlideAnalysis."""
        prs = Presentation()
        prs.slide_width = Inches(self.slide_width)
        prs.slide_height = Inches(self.slide_height)

        blank_layout = prs.slide_layouts[6]
        slide = prs.slides.add_slide(blank_layout)

        img_w = analysis.image_size["width"]
        img_h = analysis.image_size["height"]
        scale_x = img_w / self.slide_width
        scale_y = img_h / self.slide_height

        if analysis.background_color:
            self._set_background(slide, analysis.background_color)

        shape_elements = [e for e in analysis.elements if isinstance(e, ShapeElement)]
        image_elements = [e for e in analysis.elements if isinstance(e, ImageElement)]
        text_elements = [e for e in analysis.elements if isinstance(e, TextElement)]

        for elem in shape_elements:
            self._add_shape(slide, elem, scale_x, scale_y)

        for elem in image_elements:
            self._add_image(slide, elem, scale_x, scale_y)

        for elem in text_elements:
            self._add_text(slide, elem, scale_x, scale_y)

        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        prs.save(output_path)
        return output_path

    def generate_multi(
        self, analyses: list[SlideAnalysis], output_path: str
    ) -> str:
        """Generate a single .pptx with multiple slides."""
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
            shape.fill.background()

        if elem.border_color:
            try:
                shape.line.fill.solid()
                shape.line.fill.fore_color.rgb = self._parse_color(elem.border_color)
            except Exception:
                pass
        else:
            shape.line.fill.background()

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
