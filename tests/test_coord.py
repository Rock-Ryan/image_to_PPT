from ppt_image_to_pptx.utils.coord import px_to_inches, inches_to_emu, bbox_px_to_inches


def test_px_to_inches():
    scale = 1920 / 13.33
    result = px_to_inches(960, scale)
    assert abs(result - 6.665) < 0.01


def test_inches_to_emu():
    assert inches_to_emu(1.0) == 914400
    assert inches_to_emu(0.5) == 457200


def test_bbox_px_to_inches():
    scale = 1920 / 13.33
    result = bbox_px_to_inches(
        x_px=120, y_px=80, w_px=400, h_px=60, scale=scale, slide_height_px=1080, slide_height_in=7.5
    )
    assert abs(result["left"] - 0.833) < 0.01
    assert abs(result["top"] - 0.556) < 0.01
    assert result["width"] > 0
    assert result["height"] > 0
