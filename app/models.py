from pydantic import BaseModel
from datetime import datetime
from enum import Enum

class ResizePreset(str, Enum):
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"
    CUSTOM = "custom"

# to be used with Pillow for resizing
PRESET_DIMENSIONS: dict[ResizePreset, tuple[int, int]] = {
    ResizePreset.SMALL: (150, 150),
    ResizePreset.MEDIUM: (300, 300),
    ResizePreset.LARGE: (600, 600),
}

class ImageDimensions(BaseModel):
    width: int
    height: int

# metadata about the image 
class ImageRecord(BaseModel):
    id: str
    original_filename: str
    original_dimensions: ImageDimensions
    thumbnail_dimensions: ImageDimensions
    preset: ResizePreset
    file_size_bytes: int
    content_type: str
    created_at: datetime

    class Config:
        use_enum_values = True

# what im actually storing in memory
class ImageRecordCreate(BaseModel):
    record: ImageRecord
    thumbnail_bytes: bytes