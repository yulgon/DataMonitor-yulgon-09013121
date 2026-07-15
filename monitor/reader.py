import json
import os


def list_collections(base_dir="data"):
    if not os.path.isdir(base_dir):
        return []
    return sorted(
        os.path.splitext(f)[0]
        for f in os.listdir(base_dir)
        if f.endswith(".json") and os.path.isfile(os.path.join(base_dir, f))
    )


def read_collection(name, base_dir="data"):
    path = os.path.join(base_dir, f"{name}.json")
    if not os.path.isfile(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []
