import pandas as pd

def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Remove empty rows and columns."""
    df = df.dropna(how='all')
    df = df.dropna(axis=1, how='all')
    return df