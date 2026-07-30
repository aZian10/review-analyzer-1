import pandas as pd
from pathlib import Path
from typing import List, Optional
from config.constants import REVIEW_COLUMN_CANDIDATES
from config.logging import logger
from utils.excel import clean_dataframe

class ExcelReader:
    @staticmethod
    def read_reviews(file_path: Path) -> List[str]:
        """
        Reads an Excel file and extracts the review column.
        Returns a list of review texts.
        """
        logger.info(f"Reading file: {file_path}")
        df = pd.read_excel(file_path, engine='openpyxl')
        df = clean_dataframe(df)
        review_col = ExcelReader._detect_review_column(df.columns)
        if review_col is None:
            raise ValueError(f"No review column found in {file_path}. Tried: {REVIEW_COLUMN_CANDIDATES}")
        reviews = df[review_col].dropna().astype(str).tolist()
        logger.info(f"Found {len(reviews)} reviews in {file_path}")
        return reviews

    @staticmethod
    def _detect_review_column(columns: List[str]) -> Optional[str]:
        for col in columns:
            if col.lower() in [c.lower() for c in REVIEW_COLUMN_CANDIDATES]:
                return col
        return None