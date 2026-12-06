import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "raw" / "quantum_industry_intelligence_dataset.xlsx"

REQUIRED_SHEETS = [
    "News_Dataset",
    "Verification_Log",
    "Category_Guide",
    "Data_Quality_Audit"
]
        
if not DATA_PATH.is_file():
    raise FileNotFoundError(
        f"Data set not found {DATA_PATH}"
    )
print("Dataset located successfully")

with pd.ExcelFile(DATA_PATH) as workbook:
    available_sheets = workbook.sheet_names
    print("\nAvailable worksheets:")
    for sheet in available_sheets:
        print(repr(sheet))
        
    missing_sheets =[
        sheet for sheet in REQUIRED_SHEETS
        if sheet not in available_sheets
    ]

    if missing_sheets:
        raise ValueError(
            f"Missing required worksheets: {missing_sheets}"
        )
    print("\nWorksheet validation passed.")
    
    data_sets = {}
    for sheet in REQUIRED_SHEETS:
        data_sets[sheet] = pd.read_excel(
            workbook,
            sheet_name=sheet
        )
        
    print("\nDataset extraction completed.")
    print("\nDataset dimensions:")
    
    for sheet, df in data_sets.items():
    
        rows, columns = df.shape
    
        print(f"{sheet}: {rows} rows, {columns} columns")    
    
        
