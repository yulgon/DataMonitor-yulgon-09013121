import json
import os


def list_collections(base_dir="data"):
    if not os.path.isdir(base_dir):
        return []
    return sorted(
        os.path.splitext(f)[0]
        for f in os.listdir(base_dir)
        if f.endswith(".json")
    )


def read_collection(name, base_dir="data"):
    path = os.path.join(base_dir, f"{name}.json")
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
