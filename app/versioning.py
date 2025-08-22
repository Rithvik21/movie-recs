import os, glob

ART_DIR = os.path.join(os.getcwd(), "artifacts")

def latest_version() -> str | None:
    files = glob.glob(os.path.join(ART_DIR, "model_*.pkl"))
    if not files:
        return None
    # pick the newest by mtime
    files.sort(key=os.path.getmtime, reverse=True)
    name = os.path.basename(files[0])
    return name.split(".")[0].replace("model_","")

def path_for_version(version: str) -> str:
    return os.path.join(ART_DIR, f"model_{version}.pkl")
