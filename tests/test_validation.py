import copy
import unittest
from pathlib import Path
from unittest import mock

from quantum_industry_intelligence.validation.pipeline import (
    load_validation_datasets,
    validate_required_files,
)
from quantum_industry_intelligence.validation.report import (
    Severity,
    ValidationReport,
)
from quantum_industry_intelligence.validation.rules import validate_all

class ValidationReportTests(unittest.TestCase):
    def test_report_is_invalid_only_for_critical_issues(self) -> None:
        report = ValidationReport()
        report.add(
            Severity.WARNING,
            "warning",
            "Warning-only issue",
        )

        self.assertTrue(report.is_valid)

        report.add(
            Severity.CRITICAL,
            "critical",
            "Critical issue",
        )

        self.assertFalse(report.is_valid)
        self.assertEqual(report.to_dict()["summary"]["critical"], 1)

    def test_required_file_validation_reports_missing_paths(self) -> None:
        report = ValidationReport()

        with mock.patch(
            "quantum_industry_intelligence.validation.pipeline."
            "PROJECT_PATHS"
        ) as paths:
            paths.cleaned_news_workbook = Path("/missing/news.xlsx")
            paths.technology_taxonomy = Path("/missing/taxonomy.csv")
            paths.technology_mappings = Path("/missing/mappings.csv")
            paths.organizations = Path("/missing/organizations.csv")
            paths.record_organization_mappings = (
                Path("/missing/record-organizations.csv")
            )

            valid = validate_required_files(report)

        self.assertFalse(valid)
        self.assertEqual(
            report.critical[0].code,
            "missing-required-file",
        )

class ValidationRulesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.datasets = load_validation_datasets()

    def test_current_datasets_pass(self) -> None:
        report = validate_all(self.datasets)

        self.assertTrue(report.is_valid)
        self.assertEqual(report.critical, [])

    def test_unmatched_foreign_key_is_critical(self) -> None:
        datasets = copy.deepcopy(self.datasets)
        datasets["record_organization_mappings"].loc[
            0,
            "Organisation ID",
        ] = "ORG-999"

        report = validate_all(datasets)

        self.assertFalse(report.is_valid)
        self.assertIn(
            "unmatched-foreign-key",
            [issue.code for issue in report.critical],
        )

    def test_duplicate_relationship_is_critical(self) -> None:
        datasets = copy.deepcopy(self.datasets)
        datasets["record_technology_mappings"] = (
            datasets["record_technology_mappings"].iloc[:1].copy()
        )
        datasets["record_technology_mappings"] = (
            datasets["record_technology_mappings"].loc[
                datasets["record_technology_mappings"].index.repeat(2)
            ].reset_index(drop=True)
        )

        report = validate_all(datasets)

        self.assertFalse(report.is_valid)
        self.assertIn(
            "duplicate-technology-link",
            [issue.code for issue in report.critical],
        )

    def test_missing_evidence_is_critical(self) -> None:
        datasets = copy.deepcopy(self.datasets)
        datasets["record_technology_mappings"].loc[0, "Evidence"] = ""

        report = validate_all(datasets)

        self.assertFalse(report.is_valid)
        self.assertIn(
            "missing-evidence",
            [issue.code for issue in report.critical],
        )

    def test_unlocated_evidence_is_critical(self) -> None:
        datasets = copy.deepcopy(self.datasets)
        datasets["record_technology_mappings"].loc[
            0,
            "Evidence",
        ] = "Evidence absent from the source record"

        report = validate_all(datasets)

        self.assertFalse(report.is_valid)
        self.assertIn(
            "evidence-not-located",
            [issue.code for issue in report.critical],
        )

if __name__ == "__main__":
    unittest.main()
