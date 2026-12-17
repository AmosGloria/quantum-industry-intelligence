from collections.abc import Iterable, Mapping

import pandas as pd

def validate_worksheets(
    available_sheets: Iterable[str],
    required_sheets: Iterable[str],
) -> None:
    available = set(available_sheets)
    missing_sheets = [
        sheet_name
        for sheet_name in required_sheets
        if sheet_name not in available
    ]

    if missing_sheets:
        raise ValueError(
            f"Missing required worksheets: {missing_sheets}"
        )

def validate_columns(
    data_sets: Mapping[str, pd.DataFrame],
    required_columns: Mapping[str, Iterable[str]],
) -> list[str]:
    warnings: list[str] = []

    for sheet_name, data_frame in data_sets.items():
        expected_columns = list(required_columns[sheet_name])
        actual_columns = data_frame.columns.tolist()

        duplicate_columns = data_frame.columns[
            data_frame.columns.duplicated()
        ].tolist()

        if duplicate_columns:
            raise ValueError(
                f"{sheet_name}: Duplicate columns: {duplicate_columns}"
            )

        missing_columns = [
            column_name
            for column_name in expected_columns
            if column_name not in actual_columns
        ]

        if missing_columns:
            raise ValueError(
                f"{sheet_name}: Missing columns: {missing_columns}"
            )

        unexpected_columns = [
            column_name
            for column_name in actual_columns
            if column_name not in expected_columns
        ]

        if unexpected_columns:
            warnings.append(
                f"{sheet_name}: Unexpected columns: {unexpected_columns}"
            )

    return warnings

