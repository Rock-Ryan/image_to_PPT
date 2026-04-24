from ppt_image_to_pptx.models.schema import (
    BBox, TextStyle, TextElement, ShapeElement, ImageElement,
    SlideAnalysis, PptxOutput, BatchResult,
)


def test_bbox_creation():
    bbox = BBox(x=10, y=20, width=100, height=50)
    assert bbox.x == 10
    assert bbox.y == 20
    assert bbox.width == 100
    assert bbox.height == 50


def test_text_style_defaults():
    style = TextStyle()
    assert style.font_name is None
    assert style.bold is False
    assert style.color is None


def test_text_element():
    elem = TextElement(
        type="text",
        content="Hello",
        bbox=BBox(x=0, y=0, width=100, height=30),
        style=TextStyle(font_name="Arial", font_size=24, bold=True, color="#000000"),
    )
    assert elem.type == "text"
    assert elem.content == "Hello"
    assert elem.style.bold is True


def test_shape_element():
    elem = ShapeElement(
        type="shape",
        shape_type="rect",
        bbox=BBox(x=0, y=0, width=1920, height=1080),
        fill_color="#F0F4FF",
        border_color=None,
    )
    assert elem.shape_type == "rect"
    assert elem.fill_color == "#F0F4FF"


def test_image_element():
    elem = ImageElement(
        type="image",
        bbox=BBox(x=800, y=200, width=300, height=250),
        source="extracted_region_0.png",
    )
    assert elem.type == "image"
    assert elem.source == "extracted_region_0.png"


def test_slide_analysis():
    analysis = SlideAnalysis(
        image_size={"width": 1920, "height": 1080},
        elements=[],
        background_color="#FFFFFF",
    )
    assert analysis.image_size["width"] == 1920
    assert analysis.background_color == "#FFFFFF"


def test_pptx_output():
    output = PptxOutput(
        output_path="out.pptx",
        elements_count={"text": 5, "shape": 3, "image": 1},
        status="success",
    )
    assert output.status == "success"


def test_batch_result():
    result = BatchResult(
        output_path="merged.pptx",
        total_slides=2,
        results=[
            PptxOutput(output_path="a.pptx", elements_count={"text": 1, "shape": 0, "image": 0}, status="success"),
            PptxOutput(output_path="b.pptx", elements_count={"text": 2, "shape": 1, "image": 0}, status="success"),
        ],
    )
    assert result.total_slides == 2
