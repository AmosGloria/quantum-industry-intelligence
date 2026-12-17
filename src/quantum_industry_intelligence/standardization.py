from collections.abc import Mapping

import pandas as pd

COUNTRY_MAPPINGS: Mapping[str, str] = {
    "France (multinational research)": "France",
}

def strip_string_values(data_frame: pd.DataFrame) -> pd.DataFrame:
    result = data_frame.copy()

    string_columns = result.select_dtypes(
        include=["object", "string"]
    ).columns

    for column_name in string_columns:
        result[column_name] = result[column_name].map(
            lambda value: value.strip() if isinstance(value, str) else value
        )

    return result

def standardize_countries(
    data_frame: pd.DataFrame,
    column_name: str = "Country",
    output_column: str = "Standardised Country",
    mappings: Mapping[str, str] = COUNTRY_MAPPINGS,
) -> pd.DataFrame:
    result = data_frame.copy()
    result[output_column] = result[column_name].replace(mappings)
    return result

