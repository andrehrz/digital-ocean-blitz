import asyncio
import uuid
from datetime import datetime
from typing import Optional

from resize import resize_image
from fastapi import FastAPI, UploadFile, File, HTTPException, Query, Response
from fastapi.concurrency import run_in_threadpool

from models import ImageRecord, ImageRecordCreate, ImageDimensions, ResizePreset, PRESET_DIMENSIONS


app = FastAPI()

store: dict[str, ImageRecordCreate] = {}
store_lock = asyncio.Lock()

ALLOWED_CONTENT_TYPE = "image/jpeg"

@app.post("/images", response_model=ImageRecord)
async def upload_image(
    file: UploadFile = File(...),
    preset: ResizePreset = Query(default=ResizePreset.MEDIUM),
    custom_width: Optional[int] = Query(default=None, gt=0, le=4000),
    custom_height: Optional[int] = Query(default=None, gt=0, le=4000),
):
    if file.content_type != ALLOWED_CONTENT_TYPE:
        raise HTTPException(status_code=415, detail="Only JPEG images are supported")

    if preset == ResizePreset.CUSTOM and (not custom_width or not custom_height):
        raise HTTPException(status_code=400, detail="custom_width and custom_height required when preset is custom")

    if preset != ResizePreset.CUSTOM and (custom_width or custom_height):
        raise HTTPException(status_code=400, detail="custom dimensions provided but preset is not custom")

    image_bytes = await file.read()

    if preset == ResizePreset.CUSTOM:
        target = (custom_width, custom_height)
    else:
        target = PRESET_DIMENSIONS[preset]

    thumbnail_bytes, original_dims, thumbnail_dims = await run_in_threadpool(resize_image, image_bytes, target)

    record = ImageRecord(
        id=str(uuid.uuid4()),
        original_filename=file.filename,
        original_dimensions=original_dims,
        thumbnail_dimensions=thumbnail_dims,
        preset=preset,
        file_size_bytes=len(thumbnail_bytes),
        content_type=file.content_type,
        created_at=datetime.utcnow(),
    )

    async with store_lock:
        store[record.id] = ImageRecordCreate(record=record, thumbnail_bytes=thumbnail_bytes)

    return record

@app.get("/images/{id}", response_model=ImageRecord)
async def get_image_metadata(id: str):
    async with store_lock:
        entry = store.get(id)

    if not entry:
        raise HTTPException(status_code=404, detail=f"Image {id} not found")

    return entry.record

@app.get("/images/{id}/file")
async def get_image_file(id: str):
    async with store_lock:
        entry = store.get(id)

    if not entry:
        raise HTTPException(status_code=404, detail=f"Image {id} not found")

    return Response(
        content=entry.thumbnail_bytes,
        media_type=entry.record.content_type,
        headers={"Content-Disposition": f"attachment; filename={entry.record.original_filename}"}
    )