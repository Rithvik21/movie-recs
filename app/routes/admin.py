from fastapi import APIRouter, UploadFile, File, BackgroundTasks
import pandas as pd
from ..data import load_ratings_csv
from ..model import train_and_version
from ..config import DATA_PATH
from typing import Optional

router = APIRouter(prefix="/admin", tags=["admin"])

@router.post("/train")
def train(background_tasks: BackgroundTasks, data_path: Optional[str] = None):
    path = data_path or DATA_PATH
    df = load_ratings_csv(path)
    # Training can be heavy; demonstrate background task pattern
    def _train():
        train_and_version(df)
    background_tasks.add_task(_train)
    return {"status": "training_started", "data_path": path}

@router.post("/train_now")
def train_now(data_path: Optional[str] = None):
    path = data_path or DATA_PATH
    df = load_ratings_csv(path)
    meta = train_and_version(df)
    return meta
