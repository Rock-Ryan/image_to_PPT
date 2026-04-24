import os
import tempfile
from PIL import Image
from ppt_image_to_pptx.pipeline.vision import VisionAnalyzer, build_vision_prompt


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
    img = Image.new("RGB", (800, 600), "white")
    with tempfile.TemporaryDirectory() as tmpdir:
        img_path = os.path.join(tmpdir, "test.png")
        img.save(img_path)

        analyzer = VisionAnalyzer(model="none")
        result = analyzer.analyze(img_path)
        assert result.layout_type == "unknown"
