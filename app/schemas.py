from pydantic import BaseModel, Field
from typing import List, Optional

class RatingIn(BaseModel):
    user_id: int
    item_id: int
    rating: float = Field(ge=0.0, le=5.0)

class TrainResponse(BaseModel):
    version: int
    path: str

class RecOut(BaseModel):
    item_id: int
    score: float

class RecsResponse(BaseModel):
    model_version: int
    items: List[RecOut]
