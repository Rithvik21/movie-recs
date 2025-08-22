from fastapi import APIRouter, UploadFile, File
import pandas as pd
import os
from ..config import DATA_PATH

router = APIRouter(prefix="/ratings", tags=["ratings"])

@router.post("/upload")
async def upload(file: UploadFile = File(...)):
    content = await file.read()
    path = DATA_PATH
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(content)
    return {"ok": True, "path": path, "size": len(content)}
