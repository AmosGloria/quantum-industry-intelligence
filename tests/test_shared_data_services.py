import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from quantum_industry_intelligence.config import PROJECT_PATHS
from quantum_industry_intelligence.data_access import load_workbook
from quantum_industry_intelligence.schemas import validate_columns
from quantum_industry_intelligence.standardization import (
    standardize_countries,
    strip_string_values,
)

class ProjectPathsTests(unittest.TestCase):
    def test_project_paths_resolve_from_package_location(self) -> None:
        self.assertEqual(
            PROJECT_PATHS.root,
            Path(__file__).resolve().parents[1],
        )
        self.assertTrue(PROJECT_PATHS.raw_news_workbook.is_file())
        self.assertTrue(PROJECT_PATHS.cleaned_news_workbook.is_file())

class DataAccessTests(unittest.TestCase):
    def test_load_workbook_strips_column_whitespace(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            workbook_path = Path(temporary_directory) / "data.xlsx"

            pd.DataFrame({" Value ": [1]}).to_excel(
                workbook_path,
                sheet_name="Data",
                index=False,
            )

            data_sets = load_workbook(workbook_path, ["Data"])

        self.assertEqual(data_sets["Data"].columns.tolist(), ["Value"])

    def test_validate_columns_reports_unexpected_columns(self) -> None:
        data_sets = {
            "Data": pd.DataFrame(
                {
                    "Required": [1],
                    "Unexpected": [2],
                }
            )
        }

        warnings = validate_columns(
            data_sets,
            {"Data": ["Required"]},
        )

        self.assertEqual(
            warnings,
            ["Data: Unexpected columns: ['Unexpected']"],
        )


class StandardizationTests(unittest.TestCase):
    def test_strip_string_values_preserves_non_strings(self) -> None:
        source = pd.DataFrame(
            {
                "Text": [" value ", None],
                "Count": [1, 2],
            }
        )

        result = strip_string_values(source)

        self.assertEqual(result["Text"].iloc[0], "value")
        self.assertTrue(pd.isna(result["Text"].iloc[1]))
        self.assertEqual(result["Count"].tolist(), [1, 2])
        self.assertEqual(source["Text"].iloc[0], " value ")
        self.assertTrue(pd.isna(source["Text"].iloc[1]))

    def test_standardize_countries_uses_controlled_mapping(self) -> None:
        source = pd.DataFrame(
            {
                "Country": [
                    "France (multinational research)",
                    "Japan",
                ]
            }
        )

        result = standardize_countries(source)

        self.assertEqual(
            result["Standardised Country"].tolist(),
            ["France", "Japan"],
        )


class ImportSafetyTests(unittest.TestCase):
    def test_analytical_modules_import_without_console_output(self) -> None:
        source_root = Path(__file__).resolve().parents[1] / "src"
        environment = {
            **dict(__import__("os").environ),
            "PYTHONPATH": str(source_root),
        }
        modules = [
            "clean",
            "eda",
            "extract",
            "organization_analysis",
            "technology_analysis",
            "validate",
            "validate_cleaned",
        ]
        import_code = (
            f"import {', '.join(modules)}; "
            "import importlib.util; "
            "spec = importlib.util.spec_from_file_location("
            "'organization_mappings', "
            "'../data/reference/organization_mappings.py'"
            "); "
            "module = importlib.util.module_from_spec(spec); "
            "spec.loader.exec_module(module)"
        )

        completed = subprocess.run(
            [
                sys.executable,
                "-c",
                import_code,
            ],
            check=True,
            capture_output=True,
            text=True,
            cwd=source_root,
            env=environment,
        )

        self.assertEqual(completed.stdout, "")
        self.assertEqual(completed.stderr, "")


if __name__ == "__main__":
    unittest.main()
