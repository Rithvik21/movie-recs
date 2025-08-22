from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import json
from ..model import load_current_model
from ..schemas import RecsResponse, RecOut
from ..cache import cache

router = APIRouter(prefix="/recommend", tags=["recommend"])

@router.get("/{user_id}", response_model=RecsResponse)
def recommend(user_id: int, top_n: int = Query(10, ge=1, le=100)):
    model, version, path = load_current_model()
    if not model or version is None:
        raise HTTPException(status_code=503, detail="Model not trained yet. Call /admin/train or /admin/train_now.")
    cache_key = f"rec:v{version}:u{user_id}:n{top_n}"
    cached = cache.get(cache_key)
    if cached:
        items = json.loads(cached.decode()) if isinstance(cached, (bytes,bytearray)) else json.loads(cached)
        return RecsResponse(model_version=version, items=[RecOut(**i) for i in items])
    recs = model.recommend(user_id, top_n=top_n)
    items = [{"item_id": int(i), "score": float(s)} for i,s in recs]
    cache.set(cache_key, json.dumps(items))
    return RecsResponse(model_version=version, items=[RecOut(**i) for i in items])
