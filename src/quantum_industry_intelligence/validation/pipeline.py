from pathlib import Path

import pandas as pd

from quantum_industry_intelligence.config import PROJECT_PATHS
from quantum_industry_intelligence.data_access import load_csv, load_workbook
from quantum_industry_intelligence.validation.report import (
    Severity,
    ValidationReport,
)
from quantum_industry_intelligence.validation.rules import validate_all


REQUIRED_SHEETS = [
    "News_Dataset",
    "Verification_Log",
    "Category_Guide",
    "Data_Quality_Audit",
]


def validate_required_files(
    report: ValidationReport,
) -> bool:
    required_files = [
        PROJECT_PATHS.cleaned_news_workbook,
        PROJECT_PATHS.technology_taxonomy,
        PROJECT_PATHS.technology_mappings,
        PROJECT_PATHS.organizations,
        PROJECT_PATHS.record_organization_mappings,
    ]
    missing = [
        str(path)
        for path in required_files
        if not path.is_file()
    ]

    if missing:
        report.add(
            Severity.CRITICAL,
            "missing-required-file",
            f"Missing required files: {missing}",
        )

    return not missing


def validate_required_sheets(
    report: ValidationReport,
) -> bool:
    workbook_path = PROJECT_PATHS.cleaned_news_workbook

    if not workbook_path.is_file():
        return False

    with pd.ExcelFile(workbook_path) as workbook:
        missing = [
            sheet_name
            for sheet_name in REQUIRED_SHEETS
            if sheet_name not in workbook.sheet_names
        ]

    if missing:
        report.add(
            Severity.CRITICAL,
            "missing-required-sheet",
            f"Missing required worksheets: {missing}",
        )

    return not missing


def load_validation_datasets(
    report: ValidationReport | None = None,
) -> dict[str, pd.DataFrame]:
    if report is None:
        report = ValidationReport()

    if not validate_required_files(report):
        raise FileNotFoundError(
            "One or more required validation files are missing."
        )

    if not validate_required_sheets(report):
        raise ValueError("One or more required worksheets are missing.")

    workbook = load_workbook(
        PROJECT_PATHS.cleaned_news_workbook,
        REQUIRED_SHEETS,
        keep_default_na=False,
    )

    return {
        "news_records": workbook["News_Dataset"],
        "verification_records": workbook["Verification_Log"],
        "industry_categories": workbook["Category_Guide"],
        "data_quality_audit": workbook["Data_Quality_Audit"],
        "technology_taxonomy": load_csv(
            PROJECT_PATHS.technology_taxonomy
        ),
        "record_technology_mappings": load_csv(
            PROJECT_PATHS.technology_mappings
        ),
        "organizations": load_csv(PROJECT_PATHS.organizations),
        "record_organization_mappings": load_csv(
            PROJECT_PATHS.record_organization_mappings
        ),
    }


def run_validation() -> ValidationReport:
    report = ValidationReport()

    try:
        datasets = load_validation_datasets(report)
    except (FileNotFoundError, ValueError) as error:
        if not report.critical:
            report.add(
                Severity.CRITICAL,
                "validation-load-failure",
                str(error),
            )

        return report

    report.extend(validate_all(datasets))
    return report


def main() -> None:
    report = run_validation()
    output_path = (
        PROJECT_PATHS.root / "reports" / "validation_report.json"
    )
    report.write_json(output_path)

    print(
        f"Validation {'PASS' if report.is_valid else 'FAIL'}: "
        f"{len(report.critical)} critical, "
        f"{len(report.warnings)} warnings, "
        f"{len(report.informational)} informational"
    )
    print(f"Report: {output_path}")

    if not report.is_valid:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
