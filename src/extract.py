
from pathlib import Path

from quantum_industry_intelligence.config import PROJECT_PATHS
from quantum_industry_intelligence.data_access import (
    load_workbook,
    require_file,
)
from quantum_industry_intelligence.schemas import (
    validate_columns as validate_data_columns,
)
from quantum_industry_intelligence.schemas import (
    validate_worksheets as validate_required_worksheets,
)

DATA_PATH = PROJECT_PATHS.raw_news_workbook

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

    require_file(file_path)

    print("Dataset located successfully.")

# WORKSHEET VALIDATION

def validate_worksheets(available_sheets, required_sheets):
    """Confirm that all required worksheets exist."""

    validate_required_worksheets(available_sheets, required_sheets)

    print("\nWorksheet validation passed.")

# COLUMN SCHEMA VALIDATION

def validate_columns(data_sets, required_columns):
    """Validate the column schemas of extracted datasets."""

    print("\nColumn schema validation:")

    warnings = validate_data_columns(
        data_sets,
        required_columns,
    )

    for warning in warnings:
        print(f"Warning - {warning}")

    for sheet in data_sets:
        print(f"{sheet}: Required columns validated.")

    print("\nColumn schema validation completed.")

# DATA EXTRACTION

def extract_datasets(file_path=DATA_PATH):
    """Extract, normalize and validate workbook datasets."""

    file_path = Path(file_path)

    validate_source_file(file_path)

    data_sets = load_workbook(
        file_path,
        REQUIRED_SHEETS,
    )

    print("\nAvailable worksheets:")

    for sheet in REQUIRED_SHEETS:
        print(repr(sheet))

    validate_worksheets(
        data_sets,
        REQUIRED_SHEETS,
    )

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

def main() -> None:
    data_sets = extract_datasets()

    display_dataset_metadata(data_sets)


if __name__ == "__main__":
    main()
