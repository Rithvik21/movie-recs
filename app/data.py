import pandas as pd
from typing import Tuple

def load_ratings_csv(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    required = {"user_id","item_id","rating"}
    if not required.issubset(df.columns):
        raise ValueError(f"CSV must contain columns {required}")
    return df[["user_id","item_id","rating"]].astype({"user_id":int,"item_id":int,"rating":float})
