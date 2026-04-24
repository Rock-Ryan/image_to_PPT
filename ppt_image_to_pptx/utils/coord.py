from __future__ import annotations


EMU_PER_INCH = 914400


def px_to_inches(px: float, scale: float) -> float:
    """Convert pixel value to inches given a scale factor (px_per_inch)."""
    return px / scale


def inches_to_emu(inches: float) -> int:
    """Convert inches to EMU (English Metric Units)."""
    return int(inches * EMU_PER_INCH)


def bbox_px_to_inches(
    x_px: int,
    y_px: int,
    w_px: int,
    h_px: int,
    scale: float,
    slide_height_px: int,
    slide_height_in: float,
) -> dict[str, float]:
    """Convert a bounding box from pixel coords to inches."""
    y_scale = slide_height_px / slide_height_in
    return {
        "left": px_to_inches(x_px, scale),
        "top": px_to_inches(y_px, y_scale),
        "width": px_to_inches(w_px, scale),
        "height": px_to_inches(h_px, y_scale),
    }
