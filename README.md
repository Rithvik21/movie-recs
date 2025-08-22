# Movie Recommendation API

FastAPI service with collaborative filtering (Surprise SVD), containerized with Docker and ready for AWS ECS.
- Model versioning (saved artifacts per version)
- Query-result caching (Redis if available, otherwise in-memory TTL)
- Basic analytics logging (CSV) for latency, cache-hit rate, engagement
- Sample dataset + training script
- Simple load test script

## Quickstart (local, no Docker)
```bash
cd movie-recs
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Train a model (creates artifacts/model_v1.pkl)
python scripts/train.py --data data/sample_ratings.csv --version v1

# Run API
export MODEL_VERSION=v1
uvicorn app.main:app --reload --port 8001
# Docs: http://localhost:8001/docs
```

## Docker / Compose
```bash
docker compose up --build
# API:    http://localhost:8001
# Redis:  redis://localhost:6379
```

## Endpoints
- `GET /health` — health check
- `GET /model` — active model info
- `GET /recommendations?user_id=123&k=10&version=v1` — top-k movie recommendations for user
- `POST /warm_cache?user_id=123&k=10&version=v1` — prefill cache
- `POST /reload?version=v1` — hot-swap model to a different trained version

## Notes
- If `REDIS_URL` is set (e.g., `redis://localhost:6379/0`), the service uses Redis; else it falls back to in-memory cache.
- Analytics are written to `logs/analytics.csv` (created on first request).
