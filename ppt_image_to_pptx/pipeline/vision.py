from __future__ import annotations

import base64
import json
import logging
from pathlib import Path

from ppt_image_to_pptx.models.schema import VisionResult, VisionElement

logger = logging.getLogger(__name__)


def build_vision_prompt() -> str:
    """Build the prompt sent to the Vision LLM."""
    return """Analyze this PowerPoint slide image and extract structured information.

Return a JSON object with this exact structure:
{
    "layout_type": "one of: title_slide, title_and_content, two_column, blank, section_header, comparison, content_with_caption, unknown",
    "background_color": "hex color like #FFFFFF or null",
    "color_scheme": {
        "primary": "hex color of primary/dominant color",
        "accent": "hex color of accent/highlight color",
        "text": "hex color of main text"
    },
    "elements": [
        {
            "type": "text",
            "role": "one of: title, subtitle, body, list_item, note, page_number, caption",
            "style_hint": "one of: large_bold, large_normal, medium_bold, medium_normal, small_bold, small_normal",
            "color": "hex color of this text"
        },
        {
            "type": "shape",
            "shape_type": "one of: rect, oval, round_rect, line, triangle",
            "role": "one of: accent_bar, container, divider, background_fill, decoration, icon_bg",
            "fill_color": "hex color or null"
        },
        {
            "type": "image",
            "role": "one of: illustration, icon, logo, photo, chart, diagram"
        }
    ]
}

Rules:
- List elements in visual reading order (top-to-bottom, left-to-right)
- Identify ALL visible elements - do not skip any
- For text elements, estimate role from size/position (large top = title, etc.)
- For shape elements, describe the shape type and fill color
- For image/icon regions, just identify the role
- Do NOT include coordinates - those come from OCR
- Be precise about colors - sample from the image"""


def _encode_image(image_path: str) -> str:
    """Encode an image file to base64."""
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def _get_media_type(image_path: str) -> str:
    """Determine media type from file extension."""
    ext = Path(image_path).suffix.lower()
    return {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".bmp": "image/bmp",
        ".webp": "image/webp",
    }.get(ext, "image/png")


class VisionAnalyzer:
    """Analyze slide images using Vision LLMs."""

    def __init__(self, model: str = "claude", api_key: str | None = None):
        self.model = model
        self.api_key = api_key

    def analyze(self, image_path: str) -> VisionResult:
        """Analyze a slide image and return structured layout/style data."""
        if self.model == "none":
            return VisionResult()

        if not Path(image_path).exists():
            logger.error(f"Image not found: {image_path}")
            return VisionResult()

        try:
            if self.model == "claude":
                return self._analyze_claude(image_path)
            elif self.model == "openai":
                return self._analyze_openai(image_path)
            elif self.model == "qwen":
                return self._analyze_qwen(image_path)
            else:
                logger.error(f"Unknown vision model: {self.model}")
                return VisionResult()
        except Exception as e:
            logger.error(f"Vision LLM analysis failed ({self.model}): {e}")
            return VisionResult()

    def _analyze_claude(self, image_path: str) -> VisionResult:
        """Analyze using Claude API."""
        import anthropic
        from ppt_image_to_pptx.utils.config import CLAUDE_API_KEY

        api_key = self.api_key or CLAUDE_API_KEY
        client = anthropic.Anthropic(api_key=api_key)

        img_b64 = _encode_image(image_path)
        media_type = _get_media_type(image_path)

        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=4096,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": img_b64,
                            },
                        },
                        {
                            "type": "text",
                            "text": build_vision_prompt(),
                        },
                    ],
                }
            ],
        )

        return self._parse_response(response.content[0].text)

    def _analyze_openai(self, image_path: str) -> VisionResult:
        """Analyze using OpenAI GPT-4o API."""
        from openai import OpenAI
        from ppt_image_to_pptx.utils.config import OPENAI_API_KEY

        api_key = self.api_key or OPENAI_API_KEY
        client = OpenAI(api_key=api_key)

        img_b64 = _encode_image(image_path)
        media_type = _get_media_type(image_path)

        response = client.chat.completions.create(
            model="gpt-4o",
            max_tokens=4096,
            response_format={"type": "json_object"},
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{media_type};base64,{img_b64}",
                            },
                        },
                        {
                            "type": "text",
                            "text": build_vision_prompt(),
                        },
                    ],
                }
            ],
        )

        return self._parse_response(response.choices[0].message.content)

    def _analyze_qwen(self, image_path: str) -> VisionResult:
        """Analyze using Qwen VL API."""
        from openai import OpenAI
        from ppt_image_to_pptx.utils.config import QWEN_API_KEY, QWEN_MODEL

        api_key = self.api_key or QWEN_API_KEY
        client = OpenAI(
            api_key=api_key,
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        )

        img_b64 = _encode_image(image_path)
        media_type = _get_media_type(image_path)

        response = client.chat.completions.create(
            model=QWEN_MODEL,
            max_tokens=4096,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{media_type};base64,{img_b64}",
                            },
                        },
                        {
                            "type": "text",
                            "text": build_vision_prompt(),
                        },
                    ],
                }
            ],
        )

        return self._parse_response(response.choices[0].message.content)

    def _parse_response(self, text: str) -> VisionResult:
        """Parse LLM text response into VisionResult."""
        try:
            text = text.strip()
            if text.startswith("```"):
                lines = text.split("\n")
                text = "\n".join(lines[1:-1])

            data = json.loads(text)
            elements = [
                VisionElement(**elem) for elem in data.get("elements", [])
            ]
            return VisionResult(
                layout_type=data.get("layout_type", "unknown"),
                background_color=data.get("background_color"),
                color_scheme=data.get("color_scheme", {}),
                elements=elements,
            )
        except (json.JSONDecodeError, KeyError) as e:
            logger.error(f"Failed to parse Vision LLM response: {e}")
            logger.debug(f"Raw response: {text[:500]}")
            return VisionResult()
