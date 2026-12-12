
import pandas as pd
from pathlib import Path

# CONFIGURATION

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = (
    BASE_DIR / "data" / "raw"
    / "quantum_industry_intelligence_dataset.xlsx"
)

REQUIRED_SHEETS = [
    "News_Dataset",
    "Verification_Log",
    "Category_Guide",
    "Data_Quality_Audit"
]

REQUIRED_COLUMNS = {
    "News_Dataset": [
        "Record ID",
        "Company",
        "Headline",
        "Announcement Date",
        "Publication Date",
        "Country",
        "Primary Category",
        "Technology Type",
        "Development Status",
        "Primary Source URL",
        "Supporting Source URL",
        "Verification Status",
        "Verification Notes"
    ],

    "Verification_Log": [
        "Record ID",
        "Claim ID",
        "What was Checked",
        "Assessment"
    ],

    "Category_Guide": [
        "Category ID",
        "Primary Category",
        "Definition",
        "Inclusion Criteria",
        "Exclusion / Boundary Rule",
        "Example"
    ],

    "Data_Quality_Audit": [
        "Audit ID",
        "Quality Dimension",
        "Audit Check",
        "Expected Result",
        "Actual Result",
        "Audit Status",
        "Issues Identified",
        "Corrective Action",
        "Audit Date"
    ]
}

# SOURCE FILE VALIDATION

def validate_source_file(file_path):
    """Confirm that the source dataset exists."""

    if not file_path.is_file():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    print("Dataset located successfully.")

# WORKSHEET VALIDATION

def validate_worksheets(available_sheets, required_sheets):
    """Confirm that all required worksheets exist."""

    missing_sheets = [
        sheet for sheet in required_sheets
        if sheet not in available_sheets
    ]

    if missing_sheets:
        raise ValueError(
            f"Missing required worksheets: {missing_sheets}"
        )

    print("\nWorksheet validation passed.")

# COLUMN SCHEMA VALIDATION

def validate_columns(data_sets, required_columns):
    """Validate the column schemas of extracted datasets."""

    print("\nColumn schema validation:")

    for sheet, df in data_sets.items():

        expected_columns = required_columns[sheet]

        actual_columns = df.columns.tolist()

        duplicate_columns = df.columns[
            df.columns.duplicated()
        ].tolist()

        if duplicate_columns:
            raise ValueError(
                f"{sheet}: Duplicate columns: "
                f"{duplicate_columns}"
            )

        missing_columns = [
            column for column in expected_columns
            if column not in actual_columns
        ]

        unexpected_columns = [
            column for column in actual_columns
            if column not in expected_columns
        ]

        if missing_columns:
            raise ValueError(
                f"{sheet}: Missing columns: "
                f"{missing_columns}"
            )

        if unexpected_columns:
            print(
                f"Warning - {sheet}: "
                f"Unexpected columns: {unexpected_columns}"
            )

        print(f"{sheet}: Required columns validated.")

    print("\nColumn schema validation completed.")

# DATA EXTRACTION

def extract_datasets(file_path=DATA_PATH):
    """Extract, normalize and validate workbook datasets."""

    file_path = Path(file_path)

    validate_source_file(file_path)

    data_sets = {}

    with pd.ExcelFile(file_path) as workbook:

        available_sheets = workbook.sheet_names

        print("\nAvailable worksheets:")

        for sheet in available_sheets:
            print(repr(sheet))

        validate_worksheets(
            available_sheets,
            REQUIRED_SHEETS
        )

        for sheet in REQUIRED_SHEETS:

            df = pd.read_excel(
                workbook,
                sheet_name=sheet
            )

            df.columns = df.columns.str.strip()

            data_sets[sheet] = df

    print("\nDataset extraction completed.")

    validate_columns(
        data_sets,
        REQUIRED_COLUMNS
    )

    return data_sets

# DATASET METADATA

def display_dataset_metadata(data_sets):
    """Display dataset dimensions and column names."""

    print("\nDataset dimensions:")

    for sheet, df in data_sets.items():

        rows, columns = df.shape

        print(
            f"{sheet}: {rows} rows, "
            f"{columns} columns"
        )

    print("\nDataset column names:")

    for sheet, df in data_sets.items():

        print(f"\n{sheet}:")

        for index, column in enumerate(
            df.columns,
            start=1
        ):
            print(f"  {index}. {column!r}")

# MAIN EXECUTION

if __name__ == "__main__":

    data_sets = extract_datasets()

    display_dataset_metadata(data_sets)
