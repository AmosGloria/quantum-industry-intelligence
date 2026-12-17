from pathlib import Path
from typing import Iterable

import pandas as pd

def require_file(file_path: str | Path) -> Path:
    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(f"Required file not found: {path}")

    return path

def load_workbook(
    file_path: str | Path,
    sheet_names: Iterable[str],
    *,
    keep_default_na: bool = True,
) -> dict[str, pd.DataFrame]:
    path = require_file(file_path)
    requested_sheets = list(sheet_names)

    with pd.ExcelFile(path) as workbook:
        missing_sheets = [
            sheet_name
            for sheet_name in requested_sheets
            if sheet_name not in workbook.sheet_names
        ]

        if missing_sheets:
            raise ValueError(
                f"Missing required worksheets: {missing_sheets}"
            )

        data_sets = {
            sheet_name: pd.read_excel(
                workbook,
                sheet_name=sheet_name,
                keep_default_na=keep_default_na,
            )
            for sheet_name in requested_sheets
        }

    for data_frame in data_sets.values():
        data_frame.columns = data_frame.columns.str.strip()

    return data_sets


def load_csv(file_path: str | Path) -> pd.DataFrame:
    path = require_file(file_path)
    return pd.read_csv(path)

