import os

DATA_PATH = os.getenv("DATA_PATH", "data/sample_ratings.csv")
MODEL_DIR = os.getenv("MODEL_DIR", "models")
CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "60"))
USE_REDIS = os.getenv("USE_REDIS", "0") == "1"
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
