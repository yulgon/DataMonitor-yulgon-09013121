import os


def list_collections(base_dir="data"):
    if not os.path.isdir(base_dir):
        return []
    return sorted(
        os.path.splitext(f)[0]
        for f in os.listdir(base_dir)
        if f.endswith(".json")
    )
