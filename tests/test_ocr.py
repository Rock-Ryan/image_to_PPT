import os
import tempfile
from PIL import Image
from ppt_image_to_pptx.pipeline.ocr import OcrExtractor, merge_boxes_on_same_line


def test_merge_boxes_on_same_line():
    boxes = [
        {"text": "Hello", "bbox": [[10, 50], [60, 50], [60, 80], [10, 80]], "confidence": 0.99},
        {"text": "World", "bbox": [[70, 50], [120, 50], [120, 80], [70, 80]], "confidence": 0.98},
        {"text": "Second", "bbox": [[10, 150], [80, 150], [80, 180], [10, 180]], "confidence": 0.97},
    ]
    merged = merge_boxes_on_same_line(boxes, y_threshold=20)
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
    """Integration test: actually runs PaddleOCR on a generated image. May be slow on first run."""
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
        assert isinstance(results, list)
