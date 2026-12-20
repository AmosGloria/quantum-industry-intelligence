import hashlib
import tempfile
import unittest
import json
from pathlib import Path
from unittest import mock

from quantum_industry_intelligence.pipelines.run_pipeline import (
    run_pipeline,
)
from quantum_industry_intelligence.validation.report import (
    Severity,
    ValidationReport,
)


class PipelineTests(unittest.TestCase):
    def test_serialized_outputs_use_utf8_lf_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            output_directory = Path(temporary_directory) / "analytical"
            run_pipeline(output_directory)

            for output in output_directory.iterdir():
                if output.suffix not in {".csv", ".json"}:
                    continue
                content = output.read_bytes()
                self.assertNotIn(b"\r\n", content, output.name)
                content.decode("utf-8")

            manifest = json.loads(
                (output_directory / "pipeline_manifest.json").read_text(
                    encoding="utf-8"
                )
            )
            for name, expected_hash in manifest["output_files"].items():
                actual_hash = hashlib.sha256(
                    (output_directory / name).read_bytes()
                ).hexdigest()
                self.assertEqual(actual_hash, expected_hash)

    def test_pipeline_publishes_complete_manifest_and_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            output_directory = Path(temporary_directory) / "analytical"
            manifest = run_pipeline(output_directory)

            self.assertEqual(
                manifest["metrics"]["news_records"],
                25,
            )
            self.assertEqual(
                manifest["metrics"]["technology_assignments"],
                111,
            )
            self.assertEqual(
                manifest["metrics"][
                    "organization_technology_associations"
                ],
                194,
            )
            self.assertTrue(
                (output_directory / "pipeline_manifest.json").is_file()
            )
            self.assertTrue(
                (output_directory / "coverage_report.json").is_file()
            )
            self.assertTrue(
                (output_directory / "associations.csv").is_file()
            )
            self.assertTrue(
                (output_directory / "coverage_report.json").is_file()
            )

            for name, expected_hash in manifest[
                "output_files"
            ].items():
                output = output_directory / name
                self.assertTrue(output.is_file())
                actual_hash = hashlib.sha256(
                    output.read_bytes()
                ).hexdigest()
                self.assertEqual(actual_hash, expected_hash)

    def test_repeat_run_preserves_metrics_and_output_hashes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            output_directory = Path(temporary_directory) / "analytical"
            first = run_pipeline(output_directory)
            second = run_pipeline(output_directory)

            self.assertEqual(first["metrics"], second["metrics"])
            self.assertEqual(
                first["output_files"],
                second["output_files"],
            )

    def test_failed_validation_prevents_output_publication(self) -> None:
        report = ValidationReport()
        report.add(
            Severity.CRITICAL,
            "test-failure",
            "Test validation failure",
        )

        with tempfile.TemporaryDirectory() as temporary_directory:
            output_directory = Path(temporary_directory) / "analytical"

            with mock.patch(
                "quantum_industry_intelligence.pipelines."
                "run_pipeline.run_validation",
                return_value=report,
            ):
                with self.assertRaisesRegex(
                    ValueError,
                    "Validation failed",
                ):
                    run_pipeline(output_directory)

            self.assertFalse(output_directory.exists())


if __name__ == "__main__":
    unittest.main()
