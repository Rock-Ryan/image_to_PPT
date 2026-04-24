from ppt_image_to_pptx.models.schema import OcrResult, VisionResult, VisionElement
from ppt_image_to_pptx.pipeline.merge import merge_ocr_and_vision, infer_heuristic_style


def test_merge_aligned_results():
    ocr_results = [
        OcrResult(text="Title", bbox=[[10, 10], [200, 10], [200, 50], [10, 50]], confidence=0.99),
        OcrResult(text="Body text", bbox=[[10, 80], [400, 80], [400, 120], [10, 120]], confidence=0.95),
    ]
    vision_result = VisionResult(
        layout_type="title_and_content",
        background_color="#FFFFFF",
        elements=[
            VisionElement(type="text", role="title", style_hint="large_bold", color="#000000"),
            VisionElement(type="text", role="body", style_hint="normal", color="#333333"),
        ],
    )
    merged = merge_ocr_and_vision(ocr_results, vision_result, 800, 600, 13.33, 7.5)
    assert len(merged) >= 2
    text_elements = [e for e in merged if e.type == "text"]
    assert text_elements[0].content == "Title"
    assert text_elements[0].role == "title"
    assert text_elements[1].content == "Body text"
    assert text_elements[1].role == "body"


def test_merge_ocr_only():
    ocr_results = [
        OcrResult(text="Hello", bbox=[[10, 10], [100, 10], [100, 40], [10, 40]], confidence=0.99),
    ]
    vision_result = VisionResult()
    merged = merge_ocr_and_vision(ocr_results, vision_result, 800, 600, 13.33, 7.5)
    assert len(merged) == 1
    assert merged[0].content == "Hello"


def test_infer_heuristic_style_title():
    style = infer_heuristic_style("title", 7.5)
    assert style.bold is True
    assert style.font_size is not None
    assert style.font_size > 20


def test_infer_heuristic_style_body():
    style = infer_heuristic_style("body", 7.5)
    assert style.bold is False


def test_merge_with_extra_vision_elements():
    ocr_results = [
        OcrResult(text="Title", bbox=[[10, 10], [200, 10], [200, 50], [10, 50]], confidence=0.99),
    ]
    vision_result = VisionResult(
        elements=[
            VisionElement(type="text", role="title", style_hint="large_bold", color="#000000"),
            VisionElement(type="shape", shape_type="rect", role="accent_bar", fill_color="#4361EE"),
        ],
    )
    merged = merge_ocr_and_vision(ocr_results, vision_result, 800, 600, 13.33, 7.5)
    assert len(merged) == 2
    types = [e.type for e in merged]
    assert "text" in types
    assert "shape" in types
