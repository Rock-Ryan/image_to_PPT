import os
import tempfile
from ppt_image_to_pptx.models.schema import (
    TextElement, ShapeElement, ImageElement, SlideAnalysis,
    BBox, TextStyle,
)
from ppt_image_to_pptx.pipeline.generator import PptxGenerator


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
    counts = gen.count_elements(analysis)
    assert counts["text"] == 1
    assert counts["shape"] == 1


def test_generator_sets_background():
    analysis = _make_analysis()
    gen = PptxGenerator(slide_width=13.33, slide_height=7.5)
    with tempfile.TemporaryDirectory() as tmpdir:
        out_path = os.path.join(tmpdir, "test.pptx")
        gen.generate(analysis, out_path)
        assert os.path.getsize(out_path) > 0
