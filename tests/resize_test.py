import io
import pytest
from PIL import Image
from app.resize import resize_image

def _make_jpeg_bytes(size=(800, 600), color=(255, 0, 0)):
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, format="JPEG")
    return buf.getvalue()


def test_resize_image_basic():
    img_bytes = _make_jpeg_bytes((800, 600))
    thumbnail_bytes, original_dims, thumbnail_dims = resize_image(img_bytes, (200, 200))

    assert original_dims.width == 800
    assert original_dims.height == 600
    assert thumbnail_dims.width <= 200
    assert thumbnail_dims.height <= 200
    assert len(thumbnail_bytes) > 0

    out = Image.open(io.BytesIO(thumbnail_bytes))
    assert out.format == "JPEG"
    assert out.width == thumbnail_dims.width
    assert out.height == thumbnail_dims.height


def test_resize_image_corrupted():
    with pytest.raises(ValueError):
        resize_image(b"not an image", (100, 100))

