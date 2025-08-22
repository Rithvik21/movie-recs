import os, json
import pandas as pd
import numpy as np
from surprise import Dataset, Reader, SVD
from surprise.model_selection import train_test_split
from surprise import dump

from typing import List, Tuple, Dict, Optional

class Recommender:
    def __init__(self):
        self.algo = None
        self.trainset = None
        self.raw_items: List[int] = []
        self.version: Optional[str] = None

    def fit_from_csv(self, csv_path: str, version: str):
        df = pd.read_csv(csv_path)
        reader = Reader(rating_scale=(0.5, 5.0))
        data = Dataset.load_from_df(df[['user_id','item_id','rating']], reader)
        trainset = data.build_full_trainset()
        algo = SVD(n_factors=50, n_epochs=20, biased=True, random_state=42)
        algo.fit(trainset)

        # Keep item catalog
        self.trainset = trainset
        self.algo = algo
        self.raw_items = sorted(df['item_id'].unique().tolist())
        self.version = version

    def save(self, artifact_path: str):
        dump.dump(artifact_path, algo=self.algo, verbose=0)

    def load(self, artifact_path: str, df_items_path: str | None = None, version: str | None = None):
        _, algo = dump.load(artifact_path)
        self.algo = algo
        self.version = version
        # We need trainset's raw id mapping. If not persisted, create from items df if provided.
        if df_items_path and os.path.exists(df_items_path):
            items = pd.read_csv(df_items_path)
            self.raw_items = sorted(items['item_id'].unique().tolist())
        else:
            self.raw_items = list(range(1, 1001))  # fallback

    def recommend_for_user(self, user_id: int, k: int = 10) -> List[Tuple[int, float]]:
        # Predict scores for items user has not rated (approximate: score everything)
        preds = []
        for iid in self.raw_items:
            try:
                pred = self.algo.predict(uid=user_id, iid=iid).est
            except Exception:
                pred = 0.0
            preds.append((iid, float(pred)))
        preds.sort(key=lambda x: x[1], reverse=True)
        return preds[:k]
