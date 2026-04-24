# PPT Image to Editable PPTX — MCP Server Design

## Overview

Build a Python MCP Server (stdio mode) that converts PPT slide images (PNG/JPG/BMP screenshots) into editable .pptx files. Target users need to convert tens of slides, recurring long-term. Sources are mixed (AI-generated screenshots + real PPT exports). High-fidelity restoration is required: text, shapes, images/icons should all be editable.

## Architecture

```
Claude Code (MCP Client)
    │ stdio
    ▼
Python MCP Server (FastMCP)
    ├── Tool: analyze_slide   → returns structured JSON
    ├── Tool: image_to_pptx   → single image → .pptx
    ├── Tool: batch_convert   → folder of images → .pptx(s)
    │
    └── Pipeline Engine
        ├── Step1: PaddleOCR      → text + precise bounding boxes
        ├── Step2: Vision LLM     → semantic layout + style recognition
        ├── Step3: Merge          → OCR coords + LLM semantics = structured JSON
        └── Step4: python-pptx    → generate editable .pptx
```

## MCP Tool Interfaces

### Tool 1: `analyze_slide`

Analyzes a single slide image and returns structured JSON (no .pptx output).

**Parameters:**
- `image_path` (string, required): Absolute path to image file
- `vision_model` (string, optional): `claude` | `openai` | `qwen` | `none`. Defaults to config `DEFAULT_VISION_MODEL`
- `lang` (string, optional): `ch` | `en` | `ch_en`. Defaults to `ch`

**Output:**
```json
{
    "image_size": {"width": 1920, "height": 1080},
    "elements": [
        {
            "type": "text",
            "content": "项目概述",
            "bbox": {"x": 120, "y": 80, "width": 400, "height": 60},
            "style": {
                "font_name": "微软雅黑",
                "font_size": 28,
                "bold": true,
                "color": "#1A1A2E",
                "alignment": "left"
            }
        },
        {
            "type": "shape",
            "shape_type": "rect",
            "bbox": {"x": 0, "y": 0, "width": 1920, "height": 1080},
            "fill_color": "#F0F4FF",
            "border_color": null
        },
        {
            "type": "image",
            "bbox": {"x": 800, "y": 200, "width": 300, "height": 250},
            "source": "extracted_region_0.png"
        }
    ],
    "background_color": "#FFFFFF"
}
```

### Tool 2: `image_to_pptx`

One-step conversion: image → editable .pptx.

**Parameters:**
- `image_path` (string, required): Absolute path to image file
- `output_path` (string, optional): Output .pptx path. Defaults to same directory, same filename with .pptx extension
- `vision_model` (string, optional): Same as analyze_slide
- `lang` (string, optional): Same as analyze_slide
- `slide_size` (object, optional): `{"width": 13.33, "height": 7.5}` in inches. Defaults to 16:9

**Output:**
```json
{
    "output_path": "D:/slides/page1.pptx",
    "elements_count": {"text": 5, "shape": 3, "image": 1},
    "status": "success"
}
```

### Tool 3: `batch_convert`

Batch convert a folder of images.

**Parameters:**
- `input_dir` (string, required): Folder containing slide images
- `output_dir` (string, optional): Output folder. Defaults to `input_dir/output/`
- `vision_model` (string, optional): Same as above
- `lang` (string, optional): Same as above
- `merge_to_one` (boolean, optional): Merge all slides into one .pptx. Defaults to `true`
- `slide_size` (object, optional): Same as above

**Output:**
```json
{
    "output_path": "D:/slides/output/merged.pptx",
    "total_slides": 12,
    "results": [
        {"image": "page1.png", "elements_count": {"text": 5, "shape": 3, "image": 1}, "status": "success"},
        {"image": "page2.png", "elements_count": {"text": 8, "shape": 2, "image": 0}, "status": "success"},
        {"image": "page3.png", "status": "error", "error": "OCR failed: ..."}
    ]
}
```

## Pipeline Steps

### Step 1: PaddleOCR — Text Detection & Recognition

- Engine: `PaddleOCR(use_angle_cls=True, lang='ch')`
- Output per text block: `{text, bbox[[x1,y1],[x2,y2],[x3,y3],[x4,y4]], confidence}`
- Post-processing: merge fragmented OCR boxes on the same line using y-coordinate clustering + x-coordinate sorting
- Stores raw pixel coordinates for later conversion to slide coordinates

### Step 2: Vision LLM — Semantic Layout & Style Recognition

- Sends image to Vision LLM with structured extraction prompt
- LLM identifies: semantic role (title/subtitle/body/list/note/page_number), shape elements, color scheme, style hints, image/icon regions
- Does NOT need to provide precise coordinates — that comes from OCR

**Multi-model routing:**
- `claude` → Anthropic Messages API + tool_use structured output
- `openai` → OpenAI Chat Completions + response_format
- `qwen` → Qwen VL API (default model: `qwen-vl-max`, overridable via `QWEN_MODEL` env var)
- `none` → skip this step entirely, use OCR-only + heuristic rules

**LLM output schema:**
```json
{
    "layout_type": "title_and_content",
    "background_color": "#F0F4FF",
    "color_scheme": {"primary": "#1A1A2E", "accent": "#4361EE", "text": "#333333"},
    "elements": [
        {"type": "text", "role": "title", "style_hint": "large_bold", "color": "#1A1A2E"},
        {"type": "text", "role": "body", "style_hint": "normal", "color": "#333333"},
        {"type": "shape", "shape_type": "rect", "role": "accent_bar", "fill_color": "#4361EE"},
        {"type": "image", "role": "illustration"}
    ]
}
```

### Step 3: Merge — OCR Coordinates + LLM Semantics

- Sort both OCR results and LLM elements by spatial position (top-to-bottom, left-to-right)
- Align by order to pair OCR's precise coordinates with LLM's semantic understanding
- Unmatched elements: keep OCR boxes with heuristic style, or keep LLM semantics with estimated positions

**Heuristic style rules (fallback when LLM unavailable):**
- `title`: font_size = slide_height × 5%, bold
- `subtitle`: font_size = slide_height × 3%
- `body`: font_size = slide_height × 2%
- Text color: sample dominant pixel color from OCR region in the original image

### Step 4: python-pptx — Generate Editable PPTX

**Coordinate conversion:**
- `scale = image_width_px / slide_width_inches`
- `element_x_inches = element_x_px / scale`

**Element creation by type:**

| Type | python-pptx API | Details |
|------|----------------|---------|
| text | `slide.shapes.add_textbox()` | Set font name, size, bold, color, alignment from merged style |
| rect | `slide.shapes.add_shape(MSO_SHAPE.RECTANGLE)` | Set fill color, border |
| oval | `slide.shapes.add_shape(MSO_SHAPE.OVAL)` | Set fill color, border |
| round_rect | `slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE)` | Set fill color, border |
| line | `slide.shapes.add_connector()` | Set line color, width |
| image | `slide.shapes.add_picture()` | Crop region from original image, save temp PNG, insert |

**Background:** Set `slide.background.fill.solid()` with detected background color.

## Project Structure

```
PPTSKI/
├── src/
│   ├── __init__.py
│   ├── server.py              # MCP Server entry, tool registration, stdio startup
│   ├── pipeline/
│   │   ├── __init__.py
│   │   ├── ocr.py             # Step1: PaddleOCR wrapper
│   │   ├── vision.py          # Step2: Vision LLM call + multi-model routing
│   │   ├── merge.py           # Step3: OCR + LLM merge logic
│   │   ├── generator.py       # Step4: python-pptx generation
│   │   └── engine.py          # Pipeline orchestration,串联4 steps
│   ├── models/
│   │   ├── __init__.py
│   │   └── schema.py          # Pydantic models (SlideElement, AnalyzeResult, etc.)
│   └── utils/
│       ├── __init__.py
│       ├── config.py           # Env var / config loading
│       ├── image.py            # Image preprocessing (crop, color sampling)
│       └── coord.py            # Coordinate conversion (px ↔ inch ↔ EMU)
├── tests/
│   ├── test_ocr.py
│   ├── test_vision.py
│   ├── test_merge.py
│   ├── test_generator.py
│   └── test_integration.py
├── .env.example
├── pyproject.toml
├── README.md
└── output/                     # Default output directory
```

## Dependencies

```toml
[project]
name = "ppt-image-to-pptx"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = [
    "fastmcp>=0.1.0",
    "paddleocr>=2.8.0",
    "paddlepaddle>=2.6.0",
    "python-pptx>=1.0.0",
    "Pillow>=10.0.0",
    "httpx>=0.27.0",
    "anthropic>=0.30.0",
    "openai>=1.30.0",
    "pydantic>=2.0.0",
    "python-dotenv>=1.0.0",
]
```

## Configuration

Environment variables (`.env` file or system env):

```env
CLAUDE_API_KEY=sk-ant-xxx
OPENAI_API_KEY=sk-xxx
QWEN_API_KEY=sk-xxx
QWEN_MODEL=qwen-vl-max
DEFAULT_VISION_MODEL=claude
PADDLE_OCR_LANG=ch
PADDLE_USE_GPU=false
DEFAULT_SLIDE_WIDTH=13.33
DEFAULT_SLIDE_HEIGHT=7.5
```

## MCP Server Registration

Add to `~/.claude/settings.json`:

```json
{
    "mcpServers": {
        "ppt-image-to-pptx": {
            "command": "D:/Users/zhang.yan160/Desktop/PPTSKI/.venv/Scripts/python.exe",
            "args": ["-m", "src.server"],
            "cwd": "D:/Users/zhang.yan160/Desktop/PPTSKI",
            "env": {
                "CLAUDE_API_KEY": "",
                "DEFAULT_VISION_MODEL": "claude"
            }
        }
    }
}
```

## Error Handling

| Scenario | Strategy |
|----------|----------|
| Image not found / unsupported format | Return error immediately, skip pipeline |
| PaddleOCR failure | Log warning, skip OCR step, rely on Vision LLM only |
| Vision API call failure / timeout | Fallback to OCR-only + heuristic rules mode |
| OCR count ≠ LLM element count | Nearest-neighbor position matching; unmatched LLM elements keep semantics with heuristic coords |
| No text in image | Extract shapes/colors/background only, generate visual-only PPTX |
| Mixed Chinese + English | PaddleOCR `lang='ch'` handles both natively |
| Overlapping/dense text | Use IOU threshold in box merging to avoid false merges |
| Image/icon region extraction | Crop region from original image, save as temp PNG, insert into PPTX |
| Output directory missing | Auto-create |
| Single image failure in batch | Log error, continue to next image, summarize in final report |

## Key Design Decisions

1. **Pure Python MCP Server** — PaddleOCR and python-pptx are both Python-native; a single process is simplest
2. **4-step pipeline** — OCR (precision) + LLM (semantics) + Merge (best of both) + pptx (output)
3. **Multi-model routing** — Configurable Vision LLM backend, with `none` option for zero-cost OCR-only mode
4. **High-fidelity merge** — OCR provides pixel-level coordinates, LLM provides semantic understanding; combined output exceeds either alone
5. **Batch processing** — Folder-level processing with merge-to-one option for multi-slide presentations
