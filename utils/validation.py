from pathlib import Path

def validate_file_path(path: str) -> Path:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"File not found: {path}")
    if not p.is_file():
        raise ValueError(f"Not a file: {path}")
    return p

def validate_folder_path(path: str) -> Path:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Folder not found: {path}")
    if not p.is_dir():
        raise ValueError(f"Not a directory: {path}")
    return p