import os, json, time
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
from .models import RecommendResponse, Recommendation
from .cache import build_cache
from .analytics import log_event
from .versioning import latest_version, path_for_version
from .recommender import Recommender

app = FastAPI(title="Movie Recommendation API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

CACHE = build_cache()
RECSYS = Recommender()

def _load_model(version: Optional[str] = None):
    v = version or os.getenv("MODEL_VERSION") or latest_version()
    if not v:
        raise RuntimeError("No model version available. Train a model first.")
    path = path_for_version(v)
    if not os.path.exists(path):
        raise RuntimeError(f"Model artifact not found for version: {v}")
    # load model; also load items catalog if present
    items_csv = os.path.join(os.getcwd(), "data", "items_catalog.csv")
    RECSYS.load(path, df_items_path=items_csv, version=v)
    return v

# Load model at startup if available
try:
    _load_model()
except Exception:
    pass

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/model")
def model_info():
    return {"version": RECSYS.version}

@app.post("/reload")
def reload_model(version: Optional[str] = None):
    v = _load_model(version)
    return {"ok": True, "version": v}

@app.get("/recommendations", response_model=RecommendResponse)
def recommendations(user_id: int = Query(..., ge=0), k: int = Query(10, ge=1, le=100), version: Optional[str] = None):
    start = time.time()
    v = RECSYS.version or _load_model(version)

    key = CACHE.make_key("recs", user_id, k, v)
    cached = CACHE.get(key)
    if cached:
        items = [Recommendation(**d) for d in json.loads(cached)]
        latency = (time.time() - start) * 1000
        log_event({"route": "/recommendations", "user_id": user_id, "version": v, "k": k, "latency_ms": int(latency), "cache_hit": True, "result_count": len(items)})
        return RecommendResponse(user_id=user_id, version=v, items=items, cache_hit=True)

    # compute
    topk = RECSYS.recommend_for_user(user_id, k=k)
    items = [Recommendation(item_id=i, score=s) for i, s in topk]

    # cache store
    CACHE.set(key, json.dumps([i.dict() for i in items]))

    latency = (time.time() - start) * 1000
    log_event({"route": "/recommendations", "user_id": user_id, "version": v, "k": k, "latency_ms": int(latency), "cache_hit": False, "result_count": len(items)})
    return RecommendResponse(user_id=user_id, version=v, items=items, cache_hit=False)
