import os
import tempfile
from PIL import Image, ImageDraw, ImageFont
from ppt_image_to_pptx.pipeline.engine import PipelineEngine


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


def _ocr_available() -> bool:
    """Check whether PaddleOCR can be initialised in this environment.

    Uses a subprocess to avoid a fatal crash in the current process if
    the paddle C++ extension is broken (e.g. missing DLLs).
    """
    import subprocess
    import sys
    try:
        result = subprocess.run(
            [sys.executable, "-c", "import paddle; print('ok')"],
            capture_output=True,
            timeout=15,
        )
        return result.returncode == 0 and b"ok" in result.stdout
    except Exception:
        return False


def test_engine_analyze():
    engine = PipelineEngine(vision_model="none", lang="en")
    with tempfile.TemporaryDirectory() as tmpdir:
        img_path = os.path.join(tmpdir, "test.png")
        _create_test_image(img_path)
        result = engine.analyze(img_path)
        assert result.image_size["width"] == 800
        assert result.image_size["height"] == 600
        assert isinstance(result.elements, list)
        assert result.background_color is not None
        if _ocr_available():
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
