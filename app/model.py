import os, pickle, time
import numpy as np
import pandas as pd
from surprise import Dataset, Reader, SVD
from typing import List, Tuple, Optional
from .config import MODEL_DIR
from .versioning import next_version, write_current, read_current

class RecModel:
    def __init__(self, algo=None, meta: Optional[dict]=None):
        self.algo = algo or SVD(n_factors=50, n_epochs=20, random_state=42, verbose=False)
        self.meta = meta or {}
        self.items_all: set[int] = set()
        self.user_seen: dict[int, set[int]] = {}

    def fit(self, df: pd.DataFrame):
        reader = Reader(rating_scale=(0.0, 5.0))
        data = Dataset.load_from_df(df[["user_id","item_id","rating"]], reader)
        trainset = data.build_full_trainset()
        self.algo.fit(trainset)
        self.items_all = set(df["item_id"].unique().tolist())
        self.user_seen = df.groupby("user_id")["item_id"].apply(set).to_dict()

    def recommend(self, user_id: int, top_n: int = 10) -> List[Tuple[int, float]]:
        seen = self.user_seen.get(user_id, set())
        candidates = [i for i in self.items_all if i not in seen]
        # Score each candidate
        preds = [(iid, self.algo.predict(user_id, iid).est) for iid in candidates]
        preds.sort(key=lambda x: x[1], reverse=True)
        return preds[:top_n]

    def save(self, path: str):
        with open(path, "wb") as f:
            pickle.dump({"algo": self.algo, "meta": self.meta, "items_all": self.items_all, "user_seen": self.user_seen}, f)

    @staticmethod
    def load(path: str) -> "RecModel":
        with open(path, "rb") as f:
            obj = pickle.load(f)
        m = RecModel()
        m.algo = obj["algo"]; m.meta = obj.get("meta", {})
        m.items_all = obj.get("items_all", set()); m.user_seen = obj.get("user_seen", {})
        return m

def train_and_version(df: pd.DataFrame) -> dict:
    m = RecModel(meta={"trained_ts": int(time.time())})
    m.fit(df)
    ver = next_version(MODEL_DIR)
    fname = f"model_v{ver}_{int(time.time())}.pkl"
    path = os.path.join(MODEL_DIR, fname)
    os.makedirs(MODEL_DIR, exist_ok=True)
    m.save(path)
    write_current(MODEL_DIR, path, {"version": ver})
    return {"version": ver, "path": path}

def load_current_model() -> tuple[Optional[RecModel], Optional[int], Optional[str]]:
    cur = read_current(MODEL_DIR)
    if not cur: 
        return None, None, None
    path = cur.get("current_path")
    version = cur.get("version")
    if not path or not os.path.exists(path):
        return None, None, None
    m = RecModel.load(path)
    return m, version, path
