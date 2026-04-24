# PPT Image to Editable PPTX

MCP Server that converts PPT slide images (PNG/JPG/BMP screenshots) into editable `.pptx` files. Built for [Claude Code](https://claude.ai/code), using OCR + Vision LLM + python-pptx.

## What It Does

You have a PPT slide as an image (screenshot, photo, AI-generated output) and want to make it editable — move text boxes, edit content, resize shapes. This tool:

1. **OCR** — Extracts all text with precise bounding box coordinates (using RapidOCR)
2. **Vision LLM** — Analyzes layout semantics, style, colors, and shape roles (Claude / GPT-4o / Qwen VL)
3. **Merge** — Combines OCR precision with LLM understanding into structured data
4. **Generate** — Creates an editable `.pptx` with text boxes, shapes, and images at correct positions

## Quick Start

### Install

```bash
pip install git+https://github.com/Rock-Ryan/image_to_PPT.git
```

### Register MCP Server in Claude Code

In your project directory (where you want to use the tool), run:

```bash
ppt-image-to-pptx-setup
```

This auto-generates a `.mcp.json` file with the correct Python path for your machine. Then **restart Claude Code**.

### Use

In Claude Code, you now have 3 MCP tools available:

**Convert a single image:**
> "帮我把 `D:/slides/page1.png` 转成可编辑的PPTX"

**Batch convert a folder:**
> "把 `D:/slides/` 文件夹里的所有PPT图片转成可编辑的PPTX，合并到一个文件"

**Analyze without generating:**
> "分析一下 `D:/slides/page1.png` 的布局结构"

---

## Installation Details

### Prerequisites

- **Python 3.10+** (with pip)
- **Claude Code** (Claude CLI or VS Code extension)

### Install Options

**Option A: Install from GitHub (recommended)**

```bash
pip install git+https://github.com/Rock-Ryan/image_to_PPT.git
```

**Option B: Install from local clone**

```bash
git clone https://github.com/Rock-Ryan/image_to_PPT.git
cd image_to_PPT
pip install -e .
```

**Option C: Install with uv (faster)**

```bash
uv pip install git+https://github.com/Rock-Ryan/image_to_PPT.git
```

### Verify Installation

```bash
python -c "from ppt_image_to_pptx.server import mcp; print(mcp.name)"
# Output: ppt-image-to-pptx
```

---

## MCP Tools Reference

### `analyze_slide`

Analyze a slide image and return structured layout data (no `.pptx` output).

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `image_path` | string | Yes | — | Absolute path to the slide image |
| `vision_model` | string | No | config | `claude`, `openai`, `qwen`, or `none` |
| `lang` | string | No | `ch` | OCR language: `ch`, `en`, or `ch_en` |

**Returns:** JSON with `image_size`, `elements[]` (text/shape/image), `background_color`

### `image_to_pptx`

Convert a single slide image to an editable `.pptx` file.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `image_path` | string | Yes | — | Absolute path to the slide image |
| `output_path` | string | No | auto | Output `.pptx` path (default: same dir, same name) |
| `vision_model` | string | No | config | `claude`, `openai`, `qwen`, or `none` |
| `lang` | string | No | `ch` | OCR language: `ch`, `en`, or `ch_en` |
| `slide_width` | float | No | 13.33 | Slide width in inches (16:9 default) |
| `slide_height` | float | No | 7.5 | Slide height in inches (16:9 default) |

**Returns:** `output_path`, `elements_count`, `status`

### `batch_convert`

Batch convert all slide images in a folder.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `input_dir` | string | Yes | — | Directory containing slide images |
| `output_dir` | string | No | auto | Output directory (default: `input_dir/output/`) |
| `vision_model` | string | No | config | `claude`, `openai`, `qwen`, or `none` |
| `lang` | string | No | `ch` | OCR language |
| `merge_to_one` | bool | No | true | Merge all slides into one `.pptx` |
| `slide_width` | float | No | 13.33 | Slide width in inches |
| `slide_height` | float | No | 7.5 | Slide height in inches |

**Returns:** `output_path`, `total_slides`, `results[]`

---

## Configuration

### Environment Variables

Create a `.env` file in your project directory or set environment variables:

```env
# Vision LLM API Keys (only set keys for models you want to use)
CLAUDE_API_KEY=sk-ant-xxx
OPENAI_API_KEY=sk-xxx
QWEN_API_KEY=sk-xxx
QWEN_MODEL=qwen-vl-max

# Default settings
DEFAULT_VISION_MODEL=claude    # claude | openai | qwen | none
PADDLE_OCR_LANG=ch            # ch | en | ch_en
DEFAULT_SLIDE_WIDTH=13.33      # inches, 16:9
DEFAULT_SLIDE_HEIGHT=7.5       # inches, 16:9
```

### Vision Model Options

| Model | Cost/Image | Best For | API Key Needed |
|-------|-----------|----------|----------------|
| `claude` | ~$0.01-0.04 | Best layout understanding, Chinese support | `CLAUDE_API_KEY` |
| `openai` | ~$0.01-0.03 | Good overall, fast | `OPENAI_API_KEY` |
| `qwen` | ~$0.001-0.01 | Cheapest, good Chinese support | `QWEN_API_KEY` |
| `none` | Free | OCR-only mode, no API needed | None |

> **Tip:** Start with `vision_model="none"` for free OCR-only conversion, then add a Vision LLM for higher fidelity.

### Manual MCP Registration

If `ppt-image-to-pptx-setup` doesn't work, manually create `.mcp.json` in your project directory:

```json
{
  "mcpServers": {
    "ppt-image-to-pptx": {
      "command": "/path/to/your/python",
      "args": ["-m", "ppt_image_to_pptx.server"]
    }
  }
}
```

Replace `/path/to/your/python` with the output of `which python` (macOS/Linux) or `where python` (Windows).

---

## Architecture

```
Slide Image
    │
    ▼
[PaddleOCR / RapidOCR] ──→ Text + Precise Bounding Boxes
    │
    ▼
[Vision LLM (Claude/GPT/Qwen)] ──→ Semantic Layout + Style + Colors
    │
    ▼
[Merge] ──→ OCR Coordinates + LLM Semantics = Structured JSON
    │
    ▼
[python-pptx] ──→ Editable .pptx (Text Boxes / Shapes / Images)
```

### Pipeline Steps

1. **OCR** — RapidOCR extracts text with pixel-level bounding boxes. Supports Chinese, English, and mixed content.
2. **Vision LLM** — Analyzes the image for semantic roles (title/body/shape), font styles, color schemes, and shape types.
3. **Merge** — Aligns OCR boxes with LLM elements by reading order, producing unified `SlideElement[]` with both precise coordinates and semantic styling.
4. **PPTX Generation** — Creates an editable PowerPoint file with text boxes at correct positions, shapes with correct colors, and cropped image regions.

### Conversion Fidelity

| Aspect | Accuracy | Notes |
|--------|----------|-------|
| Text content | 90-95% | RapidOCR is highly accurate for CJK and Latin text |
| Text position | 75-85% | Pixel-to-inch conversion from OCR bounding boxes |
| Font style | 60-75% | LLM identifies style hints; exact font matching is approximate |
| Shape reconstruction | 50-70% | Rectangles/circles work well; complex shapes are difficult |
| Color matching | 85-95% | Direct pixel sampling from image |
| Chart/table reconstruction | 40-60% | Tables feasible; charts rendered as images |

---

## Troubleshooting

### OCR returns no text

- Ensure the image is clear (not blurry or low resolution)
- Try `lang="en"` for English-only slides
- RapidOCR models are downloaded on first use (~50MB)

### Vision LLM errors

- Check your API key is set correctly
- Try `vision_model="none"` to skip the LLM step
- LLM fallback: the pipeline automatically falls back to heuristic style rules

### PPTX looks different from the original

- OCR-only mode (`vision_model="none"`) uses heuristic font sizes — add a Vision LLM for better style matching
- Complex shapes and charts are difficult to reconstruct programmatically
- Post-processing manual adjustment is expected for production-quality results

### Import error on Windows

- Ensure you have Python 3.10+ with pip
- RapidOCR uses ONNX Runtime which requires Visual C++ Redistributable (usually pre-installed on Windows 10+)
- If ONNX Runtime fails, install it separately: `pip install onnxruntime==1.19.2`

---

## Project Structure

```
ppt_image_to_pptx/
├── __init__.py
├── server.py              # MCP Server (FastMCP), 3 tools
├── setup.py               # CLI setup tool for .mcp.json generation
├── pipeline/
│   ├── ocr.py             # RapidOCR/PaddleOCR wrapper + box merging
│   ├── vision.py          # Multi-model Vision LLM analyzer
│   ├── merge.py           # OCR + Vision merge logic
│   ├── generator.py       # python-pptx generation
│   └── engine.py          # Pipeline orchestration
├── models/
│   └── schema.py          # Pydantic data models
└── utils/
    ├── config.py           # Environment variable loading
    ├── coord.py            # Pixel ↔ inch ↔ EMU conversion
    └── image.py            # Image preprocessing, color sampling
```

## License

MIT
