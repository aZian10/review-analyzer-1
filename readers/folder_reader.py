from pathlib import Path
from typing import List, Dict
from .excel_reader import ExcelReader

class FolderReader:
    @staticmethod
    def read_all_reviews(folder_path: Path) -> Dict[str, List[str]]:
        """
        Reads all Excel files in the folder and returns a dict mapping filename to list of reviews.
        """
        result = {}
        for pattern in ["*.xlsx", "*.xls", "*.XLSX", "*.XLS"]:
            for file_path in folder_path.glob(pattern):
                if file_path.name in result:
                    continue
                try:
                    reviews = ExcelReader.read_reviews(file_path)
                    result[file_path.name] = reviews
                except Exception as e:
                    print(f"Error reading {file_path}: {e}")
        return result
