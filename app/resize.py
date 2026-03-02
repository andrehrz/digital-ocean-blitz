from PIL import Image
from models import ImageDimensions
import io

# assumes a JPEG input was validated in main.py
def resize_image(
    image_bytes: bytes,
    target: tuple[int, int]
) -> tuple[bytes, ImageDimensions, ImageDimensions]:
    
    try:
        image = Image.open(io.BytesIO(image_bytes))
    except Exception:
        raise ValueError("Could not open image, file may be corrupted")

    original_dims = ImageDimensions(width=image.width, height=image.height)

    image.thumbnail(target, Image.LANCZOS)
    thumbnail_dims = ImageDimensions(width=image.width, height=image.height)

    output = io.BytesIO()
    image.save(output, format="JPEG")

    return output.getvalue(), original_dims, thumbnail_dims