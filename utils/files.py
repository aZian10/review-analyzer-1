from pathlib import Path

def get_file_extension(file_path: Path) -> str:
    return file_path.suffix.lower()

def is_excel_file(file_path: Path) -> bool:
    return get_file_extension(file_path) in ['.xlsx', '.xls']