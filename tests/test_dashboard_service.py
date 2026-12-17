import tempfile
import unittest
import shutil
import json
from pathlib import Path

import pandas as pd

from dashboard.services.data_service import (
    DashboardFilters,
    filter_associations,
    filter_news_records,
    get_filter_options,
    load_dashboard_data,
    load_dashboard_metadata,
)


class DashboardServiceTests(unittest.TestCase):
    def test_load_dashboard_data_reads_pipeline_outputs(self) -> None:
        data = load_dashboard_data()

        self.assertEqual(len(data["news"]), 25)
        self.assertEqual(len(data["associations"]), 194)
        self.assertEqual(len(data["profiles"]), 39)
        self.assertEqual(len(data["partnerships"]), 90)

    def test_filter_options_are_dynamic_and_sorted(self) -> None:
        data = load_dashboard_data()
        options = get_filter_options(data)

        self.assertEqual(options["categories"], sorted(options["categories"]))
        self.assertIn("Hardware", options["categories"])
        self.assertIn("IBM", options["organizations"])
        self.assertIn("Physical Modality", options["dimensions"])

    def test_filters_apply_to_associations(self) -> None:
        data = load_dashboard_data()
        filtered = filter_associations(
            data["associations"],
            DashboardFilters(
                category="Partnerships",
                dimension="Physical Modality",
            ),
        )

        self.assertTrue(
            (filtered["Primary Category"] == "Partnerships").all()
        )
        self.assertTrue(
            (filtered["Dimension"] == "Physical Modality").all()
        )

    def test_missing_dashboard_output_is_explicit(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            with self.assertRaisesRegex(
                FileNotFoundError,
                "Dashboard analytical outputs are missing",
            ):
                load_dashboard_data(Path(temporary_directory))

    def test_organization_filter_constrains_source_records(self) -> None:
        data = load_dashboard_data()
        news, associations = filter_news_records(
            data["news"],
            data["associations"],
            DashboardFilters(organization="IBM"),
        )

        self.assertEqual(news["Record ID"].nunique(), 4)
        self.assertTrue(
            (associations["Organisation Name"] == "IBM").all()
        )

    def test_tampered_output_hash_is_rejected(self) -> None:
        source_directory = Path(__file__).resolve().parents[1] / "data" / "analytical"

        with tempfile.TemporaryDirectory() as temporary_directory:
            target_directory = Path(temporary_directory)
            shutil.copyfile(
                source_directory / "pipeline_manifest.json",
                target_directory / "pipeline_manifest.json",
            )
            manifest = json.loads(
                (source_directory / "pipeline_manifest.json").read_text(
                    encoding="utf-8"
                )
            )

            for file_name in manifest["output_files"]:
                shutil.copyfile(
                    source_directory / file_name,
                    target_directory / file_name,
                )

            target = target_directory / "associations.csv"
            target.write_text(
                target.read_text(encoding="utf-8") + "tampered\n",
                encoding="utf-8",
            )

            with self.assertRaisesRegex(
                ValueError,
                "hash mismatch",
            ):
                load_dashboard_metadata(target_directory)


if __name__ == "__main__":
    unittest.main()
