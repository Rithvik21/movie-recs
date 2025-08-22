import argparse, os, pandas as pd
from surprise import Dataset, Reader, SVD, dump
from app.recommender import Recommender
from app.versioning import path_for_version

def main():
    p = argparse.ArgumentParser(description="Train CF model from ratings CSV")
    p.add_argument("--data", required=True, help="CSV with columns: user_id,item_id,rating")
    p.add_argument("--version", required=True, help="model version tag, e.g., v1")
    args = p.parse_args()

    rec = Recommender()
    rec.fit_from_csv(args.data, version=args.version)
    out = path_for_version(args.version)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    rec.save(out)

    # Also write items catalog for API to map available item ids
    df = pd.read_csv(args.data)
    items_path = os.path.join(os.getcwd(), "data", "items_catalog.csv")
    df_items = pd.DataFrame({"item_id": sorted(df["item_id"].unique().tolist())})
    os.makedirs(os.path.dirname(items_path), exist_ok=True)
    df_items.to_csv(items_path, index=False)

    print(f"Saved model -> {out}")
    print(f"Saved items catalog -> {items_path}")

if __name__ == "__main__":
    main()
