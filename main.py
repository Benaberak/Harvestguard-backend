from datetime import datetime, timezone
import os
from services.shelf_life import predict_shelf_life
from datetime import datetime
from typing import Literal
from uuid import uuid4

from fastapi import FastAPI, File, Form, HTTPException,UploadFile
from pydantic import BaseModel, Field
from services.storage_engine import find_storage_options
from services.photo_analyzer import analyze_photo
from datetime import datetime, timezone
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware

from database.db import (
    initialize_database,
    save_assessment,
    get_assessment,
    get_all_assessments,
)
@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="HarvestGuard API",
    description="Crop storage and post-harvest decision support",
    version="0.3.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https......."
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


SUPPORTED_CROPS = {"tomato", "avocado", "banana"}

MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 MB
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}


@app.get("/")
def home():
    return {
        "project": "HarvestGuard",
        "status": "running",
        "message": "Welcome to the HarvestGuard backend",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/crops")
def supported_crops():
    return {
        "crops": [
            {"id": "tomato", "name": "Tomato"},
            {"id": "avocado", "name": "Avocado"},
            {"id": "banana", "name": "Banana"},
        ]
    }


@app.post("/assessments")
async def create_assessment(
    crop: Literal["tomato", "avocado", "banana"] = Form(...),
    harvest_time: datetime = Form(...),
    storage_method: str = Form(...),
    temperature_c: float | None = Form(None),
    humidity_percent: float | None = Form(None),
    photo: UploadFile = File(...),
):
    if crop not in SUPPORTED_CROPS:
        raise HTTPException(status_code=400, detail="Unsupported crop.")

    if not storage_method.strip():
        raise HTTPException(
            status_code=400,
            detail="Storage method cannot be empty.",
        )

    if temperature_c is not None and not -10 <= temperature_c <= 60:
        raise HTTPException(
            status_code=400,
            detail="Temperature must be between -10 and 60 °C.",
        )

    if humidity_percent is not None and not 0 <= humidity_percent <= 100:
        raise HTTPException(
            status_code=400,
            detail="Humidity must be between 0 and 100 percent.",
        )

    if photo.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=415,
            detail="Upload a JPEG, PNG, or WebP image.",
        )

    image_bytes = await photo.read(MAX_IMAGE_SIZE + 1)

    if not image_bytes:
        raise HTTPException(status_code=400, detail="The photo is empty.")

    if len(image_bytes) > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="Photo must be 5 MB or smaller.",
        )

        
    import tempfile

    assessment_id = str(uuid4())
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=os.path.splitext(photo.filename or ".jpg")[1],
        ) as temp_file:
            temp_file.write(image_bytes)
            temp_path = temp_file.name

        ai_analysis = analyze_photo(temp_path)

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
        shelf_life_prediction = predict_shelf_life(
        crop=crop,
        storage_method=storage_method,
        harvest_time=harvest_time,
        temperature_c=temperature_c,
        humidity_percent=humidity_percent,
    )
        assessment_record = {
        "assessment_id": assessment_id,
        "crop": crop,
        "harvest_time": harvest_time.isoformat(),
        "storage_method": storage_method,
        "temperature_c": temperature_c,
        "humidity_percent": humidity_percent,
        "photo_filename": photo.filename,
        "photo_size_bytes": len(image_bytes),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    save_assessment(assessment_record)
            

    return {
        "assessment_id": assessment_id,
        "status": "received",
        "crop": crop,
        "harvest_time": harvest_time.isoformat(),
        "storage_method": storage_method,
        "temperature_c": temperature_c,
        "humidity_percent": humidity_percent,
        "photo_filename": photo.filename,
        "photo_size_bytes": len(image_bytes),
        "ai_analysis": ai_analysis,
        
            
        "shelf_life_prediction": shelf_life_prediction,
        
    }

    # AI analysis and database saving will be added next.
    return {
        "assessment_id": assessment_id,
        "status": "received",
        "crop": crop,
        "harvest_time": harvest_time.isoformat(),
        "storage_method": storage_method,
        "temperature_c": temperature_c,
        "humidity_percent": humidity_percent,
        "photo_filename": photo.filename,
        "photo_size_bytes": len(image_bytes),
        "ai_analysis": "Not yet integrated",
        "shelf_life_prediction": "Not yet available",
    }

class StorageRequest(BaseModel):
    crop: str
    budget: str
    electricity_available: bool
    available_space: str
    available_materials: list[str] = Field(default_factory=list)


@app.post("/storage-options")
def get_storage_options(request: StorageRequest):
    try:
        return find_storage_options(
            crop=request.crop,
            budget=request.budget,
            electricity_available=request.electricity_available,
            available_space=request.available_space,
            available_materials=request.available_materials,
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error
