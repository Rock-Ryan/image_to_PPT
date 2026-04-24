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
    from ppt_image_to_pptx.server import analyze_slide
    with tempfile.TemporaryDirectory() as tmpdir:
        img_path = os.path.join(tmpdir, "test.png")
        _create_test_image(img_path)
        result = analyze_slide(image_path=img_path, vision_model="none", lang="en")
        assert "elements" in result
        assert "image_size" in result


def test_image_to_pptx_tool():
    from ppt_image_to_pptx.server import image_to_pptx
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
    from ppt_image_to_pptx.server import batch_convert
    with tempfile.TemporaryDirectory() as tmpdir:
        for i in range(2):
            _create_test_image(os.path.join(tmpdir, f"slide{i}.png"))
        out_dir = os.path.join(tmpdir, "output")
        result = batch_convert(
            input_dir=tmpdir, output_dir=out_dir, vision_model="none", lang="en", merge_to_one=True
        )
        assert result["total_slides"] == 2
