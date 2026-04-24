import os
import tempfile
from PIL import Image
from ppt_image_to_pptx.utils.image import sample_dominant_color, crop_region


def test_sample_dominant_color():
    img = Image.new("RGB", (100, 100), (255, 0, 0))
    color = sample_dominant_color(img, 10, 10, 80, 80)
    assert color.startswith("#")
    r = int(color[1:3], 16)
    assert r > 200


def test_crop_region():
    img = Image.new("RGB", (200, 200), (0, 128, 255))
    with tempfile.TemporaryDirectory() as tmpdir:
        out_path = os.path.join(tmpdir, "crop.png")
        result = crop_region(img, 50, 50, 100, 100, out_path)
        assert os.path.exists(result)
        with Image.open(result) as cropped:
            assert cropped.size == (100, 100)
