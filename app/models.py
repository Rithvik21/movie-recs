from pydantic import BaseModel, Field
from typing import List, Optional

class RecommendQuery(BaseModel):
    user_id: int = Field(..., ge=0)
    k: int = Field(10, ge=1, le=100)
    version: Optional[str] = None

class Recommendation(BaseModel):
    item_id: int
    score: float

class RecommendResponse(BaseModel):
    user_id: int
    version: str
    items: List[Recommendation]
    cache_hit: bool = False
