from __future__ import annotations

from fastmcp import FastMCP

from ppt_image_to_pptx.pipeline.engine import PipelineEngine

mcp = FastMCP(
    "ppt-image-to-pptx",
    instructions="Convert PPT slide images into editable .pptx files. Use analyze_slide to inspect an image, image_to_pptx for single conversion, or batch_convert for folders.",
)


@mcp.tool
def analyze_slide(
    image_path: str,
    vision_model: str = "",
    lang: str = "ch",
) -> dict:
    """Analyze a PPT slide image and return structured layout data.

    Args:
        image_path: Absolute path to the slide image (PNG/JPG/BMP).
        vision_model: Vision LLM to use: claude, openai, qwen, or none. Defaults to config.
        lang: OCR language: ch, en, or ch_en. Defaults to ch.
    """
    model = vision_model or None
    engine = PipelineEngine(vision_model=model, lang=lang)
    analysis = engine.analyze(image_path)
    return analysis.model_dump()


@mcp.tool
def image_to_pptx(
    image_path: str,
    output_path: str = "",
    vision_model: str = "",
    lang: str = "ch",
    slide_width: float = 0,
    slide_height: float = 0,
) -> dict:
    """Convert a single PPT slide image to an editable .pptx file.

    Args:
        image_path: Absolute path to the slide image (PNG/JPG/BMP).
        output_path: Output .pptx path. Defaults to same directory with .pptx extension.
        vision_model: Vision LLM to use: claude, openai, qwen, or none.
        lang: OCR language: ch, en, or ch_en. Defaults to ch.
        slide_width: Slide width in inches. Defaults to 13.33 (16:9).
        slide_height: Slide height in inches. Defaults to 7.5 (16:9).
    """
    kwargs = {}
    if vision_model:
        kwargs["vision_model"] = vision_model
    if lang:
        kwargs["lang"] = lang
    if slide_width:
        kwargs["slide_width"] = slide_width
    if slide_height:
        kwargs["slide_height"] = slide_height

    engine = PipelineEngine(**kwargs)
    out = output_path or None
    result = engine.convert(image_path, out)
    return result.model_dump()


@mcp.tool
def batch_convert(
    input_dir: str,
    output_dir: str = "",
    vision_model: str = "",
    lang: str = "ch",
    merge_to_one: bool = True,
    slide_width: float = 0,
    slide_height: float = 0,
) -> dict:
    """Batch convert all slide images in a folder to editable .pptx files.

    Args:
        input_dir: Directory containing slide images.
        output_dir: Output directory. Defaults to input_dir/output/.
        vision_model: Vision LLM to use: claude, openai, qwen, or none.
        lang: OCR language: ch, en, or ch_en. Defaults to ch.
        merge_to_one: Merge all slides into one .pptx file. Defaults to True.
        slide_width: Slide width in inches. Defaults to 13.33.
        slide_height: Slide height in inches. Defaults to 7.5.
    """
    kwargs = {}
    if vision_model:
        kwargs["vision_model"] = vision_model
    if lang:
        kwargs["lang"] = lang
    if slide_width:
        kwargs["slide_width"] = slide_width
    if slide_height:
        kwargs["slide_height"] = slide_height

    engine = PipelineEngine(**kwargs)
    out_dir = output_dir or None
    result = engine.batch_convert(input_dir, out_dir, merge_to_one=merge_to_one)
    return result.model_dump()


def main():
    """Entry point for the ppt-image-to-pptx CLI command."""
    mcp.run()


if __name__ == "__main__":
    main()
