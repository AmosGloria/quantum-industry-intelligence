import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "raw" / "quantum_industry_intelligence_dataset.xlsx"
if not DATA_PATH.is_file():
    raise FileNotFoundError(
        f"Data set not found {DATA_PATH}"
    )
print("Dataset located successfully")

with pd.ExcelFile(DATA_PATH) as workbook:
    print("\nAvailable worksheets:")
    for sheet in workbook.sheet_names:
        print(f"_{sheet}")