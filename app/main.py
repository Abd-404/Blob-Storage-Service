import os
import base64
import re
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from datetime import datetime, timezone

from app.database import init_db, blob_exists, insert_blob_metadata, get_blob_metadata
from app.auth import verify_token
from app.settings import STORAGE_BACKEND, STORAGE_TYPE  # ← imported from settings
from app.storage.storage_type import StorageType

# Initialize DB
init_db()

app = FastAPI()

# -------------------------------
# MODELS
# -------------------------------
class BlobRequest(BaseModel):
    id: str
    data: str


# -------------------------------
# HELPERS
# -------------------------------
def validate_blob_id(blob_id: str):
    """Only allow alphanumeric, dash, underscore."""
    if not re.match(r"^[a-zA-Z0-9_-]+$", blob_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid blob ID. Only letters, numbers, '-' and '_' allowed."
        )


# -------------------------------
# ENDPOINTS
# -------------------------------
@app.post("/v1/blobs")
async def store_blob(blob: BlobRequest, authorized: bool = Depends(verify_token)):
    blob_id = blob.id
    data_b64 = blob.data

    validate_blob_id(blob_id)

    if blob_exists(blob_id):
        raise HTTPException(status_code=400, detail="Blob with this ID already exists")

    # Decode Base64
    try:
        binary_data = base64.b64decode(data_b64)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid Base64 data")

    # Save blob using active backend
    STORAGE_BACKEND.save(blob_id, binary_data)

    # Save metadata
    insert_blob_metadata(blob_id, len(binary_data), STORAGE_TYPE)

    return {"message": f"Blob '{blob_id}' stored successfully using {STORAGE_TYPE.value} backend."}


@app.get("/v1/blobs/{blob_id}")
async def get_blob(blob_id: str, authorized: bool = Depends(verify_token)):
    validate_blob_id(blob_id)

    try:
        binary_data = STORAGE_BACKEND.retrieve(blob_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Blob not found")

    encoded_data = base64.b64encode(binary_data).decode("utf-8")

    # Retrieve metadata
    meta = get_blob_metadata(blob_id)
    if not meta:
        # fallback metadata if DB missing
        meta = {
            "size": len(binary_data),
            "created_at": datetime.now(timezone.utc).isoformat(),
            "storage_type": STORAGE_TYPE
        }

    return {
        "id": blob_id,
        "data": encoded_data,
        "size": meta["size"],
        "created_at": meta["created_at"],
        "storage_type": meta["storage_type"].value
    }
