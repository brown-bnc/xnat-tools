import shutil
from pathlib import Path


# TODO: This should take a path too so we can check the extension
def series_idx(f):
    """Return series index from filename"""
    ext = f.split(".")[-1]
    if ext == "dcm":
        return f.split("-")[1]
    elif ext == "IMA":
        return f.split(".")[3]
    else:
        return 0


# def series_idx(f: Path):
#     if f.suffix == ".dcm":
#         return f.name.split("-")[1]
#     elif f.suffix == ".IMA":
#         return f.name.split(".")[3]
#     return 0


def reset_directory(path: Path):
    shutil.rmtree(path, ignore_errors=True)
    path.mkdir(parents=True)
