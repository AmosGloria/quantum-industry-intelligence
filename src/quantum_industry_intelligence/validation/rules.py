from collections.abc import Iterable, Mapping
import re

import pandas as pd

from quantum_industry_intelligence.models.dataset_contracts import (
    DATASET_CONTRACTS,
)
from quantum_industry_intelligence.validation.report import (
    Severity,
    ValidationReport,
)


RECORD_ID_PATTERN = re.compile(r"^QNT-\d{3}$")
CLAIM_ID_PATTERN = re.compile(r"^QNT-\d{3}-C\d{2}$")
TECHNOLOGY_ID_PATTERN = re.compile(r"^(TD|PM|TC|AA|CP)-\d{3}$")
ORGANIZATION_ID_PATTERN = re.compile(r"^ORG-\d{3}$")

VALID_ASSESSMENTS = {
    "Confirmed",
    "Confirmed as announced",
    "Confirmed as reported",
    "Not established",
}
VALID_ASSIGNMENT_BASES = {"Explicit", "Contextual"}
VALID_DIMENSIONS = {
    "Technology Domain": "TD",
    "Physical Modality": "PM",
    "Technology Capability": "TC",
    "Application Area": "AA",
    "Computing Paradigm": "CP",
}


def _row_numbers(mask: pd.Series) -> tuple[int, ...]:
    return tuple(int(index + 2) for index in mask[mask].index)


def _validate_required_columns(
    dataset_name: str,
    frame: pd.DataFrame,
    report: ValidationReport,
) -> None:
    required = [
        column.name
        for column in DATASET_CONTRACTS[dataset_name].columns
        if not column.nullable
    ]
    missing = [column for column in required if column not in frame.columns]

    if missing:
        report.add(
            Severity.CRITICAL,
            "missing-required-columns",
            f"Missing required columns: {missing}",
            dataset_name,
        )


def _validate_primary_key(
    dataset_name: str,
    frame: pd.DataFrame,
    report: ValidationReport,
) -> None:
    contract = DATASET_CONTRACTS[dataset_name]
    columns = list(contract.primary_key)

    if not all(column in frame.columns for column in columns):
        return

    missing = frame[columns].isna().any(axis=1)
    if missing.any():
        report.add(
            Severity.CRITICAL,
            "missing-primary-key",
            "Primary key contains missing values.",
            dataset_name,
            _row_numbers(missing),
        )

    duplicates = frame.duplicated(subset=columns, keep=False)
    if duplicates.any():
        report.add(
            Severity.CRITICAL,
            "duplicate-primary-key",
            f"Duplicate primary key: {columns}",
            dataset_name,
            _row_numbers(duplicates),
        )


def _validate_required_values(
    dataset_name: str,
    frame: pd.DataFrame,
    report: ValidationReport,
) -> None:
    required = [
        column.name
        for column in DATASET_CONTRACTS[dataset_name].columns
        if not column.nullable
    ]

    for column in required:
        if column not in frame.columns:
            continue

        missing = frame[column].isna()
        empty = frame[column].map(
            lambda value: isinstance(value, str) and not value.strip()
        )
        invalid = missing | empty

        if invalid.any():
            report.add(
                Severity.CRITICAL,
                "missing-required-value",
                f"Required values are missing or empty in {column}.",
                dataset_name,
                _row_numbers(invalid),
            )


def _validate_foreign_keys(
    dataset_name: str,
    frame: pd.DataFrame,
    datasets: Mapping[str, pd.DataFrame],
    report: ValidationReport,
) -> None:
    contract = DATASET_CONTRACTS[dataset_name]

    for column, parent_name, parent_column in contract.foreign_keys:
        if column not in frame.columns or parent_column not in datasets[
            parent_name
        ].columns:
            continue

        valid_parents = set(datasets[parent_name][parent_column].dropna())
        unmatched = ~frame[column].isin(valid_parents)

        if unmatched.any():
            report.add(
                Severity.CRITICAL,
                "unmatched-foreign-key",
                f"{column} contains values absent from "
                f"{parent_name}.{parent_column}.",
                dataset_name,
                _row_numbers(unmatched),
            )


def validate_dataset_structure(
    datasets: Mapping[str, pd.DataFrame],
    report: ValidationReport,
) -> None:
    for dataset_name, frame in datasets.items():
        _validate_required_columns(dataset_name, frame, report)
        _validate_primary_key(dataset_name, frame, report)
        _validate_required_values(dataset_name, frame, report)
        _validate_foreign_keys(dataset_name, frame, datasets, report)


def validate_identifier_formats(
    datasets: Mapping[str, pd.DataFrame],
    report: ValidationReport,
) -> None:
    checks = (
        (
            "news_records",
            "Record ID",
            RECORD_ID_PATTERN,
        ),
        (
            "verification_records",
            "Claim ID",
            CLAIM_ID_PATTERN,
        ),
        (
            "technology_taxonomy",
            "Technology ID",
            TECHNOLOGY_ID_PATTERN,
        ),
        (
            "record_technology_mappings",
            "Technology ID",
            TECHNOLOGY_ID_PATTERN,
        ),
        (
            "organizations",
            "Organisation ID",
            ORGANIZATION_ID_PATTERN,
        ),
        (
            "record_organization_mappings",
            "Organisation ID",
            ORGANIZATION_ID_PATTERN,
        ),
    )

    for dataset_name, column, pattern in checks:
        frame = datasets[dataset_name]

        if column not in frame.columns:
            continue

        invalid = frame[column].notna() & ~frame[column].str.fullmatch(
            pattern
        )

        if invalid.any():
            report.add(
                Severity.CRITICAL,
                "invalid-identifier-format",
                f"{column} contains invalid identifiers.",
                dataset_name,
                _row_numbers(invalid),
            )


def validate_controlled_values(
    datasets: Mapping[str, pd.DataFrame],
    report: ValidationReport,
) -> None:
    controlled = (
        (
            "verification_records",
            "Assessment",
            VALID_ASSESSMENTS,
        ),
        (
            "record_technology_mappings",
            "Assignment Basis",
            VALID_ASSIGNMENT_BASES,
        ),
    )

    for dataset_name, column, allowed in controlled:
        frame = datasets[dataset_name]

        if column not in frame.columns:
            continue

        invalid = ~frame[column].isin(allowed)

        if invalid.any():
            report.add(
                Severity.CRITICAL,
                "invalid-controlled-value",
                f"{column} contains values outside the approved vocabulary.",
                dataset_name,
                _row_numbers(invalid),
            )

    news = datasets["news_records"]
    categories = datasets["industry_categories"]

    if (
        "Primary Category" in news.columns
        and "Primary Category" in categories.columns
    ):
        valid_categories = set(categories["Primary Category"].dropna())
        invalid = ~news["Primary Category"].isin(valid_categories)

        if invalid.any():
            report.add(
                Severity.CRITICAL,
                "invalid-industry-category",
                "News records contain unknown industry categories.",
                "news_records",
                _row_numbers(invalid),
            )

    taxonomy = datasets["technology_taxonomy"]

    if {"Dimension", "Technology ID"}.issubset(taxonomy.columns):
        invalid_dimension = ~taxonomy["Dimension"].isin(VALID_DIMENSIONS)

        if invalid_dimension.any():
            report.add(
                Severity.CRITICAL,
                "invalid-taxonomy-dimension",
                "Taxonomy contains unknown dimensions.",
                "technology_taxonomy",
                _row_numbers(invalid_dimension),
            )

        prefix = taxonomy["Technology ID"].str.split("-", n=1).str[0]
        expected_prefix = taxonomy["Dimension"].map(VALID_DIMENSIONS)
        mismatch = prefix.notna() & expected_prefix.notna() & (
            prefix != expected_prefix
        )

        if mismatch.any():
            report.add(
                Severity.CRITICAL,
                "taxonomy-id-dimension-mismatch",
                "Technology identifiers do not match their dimensions.",
                "technology_taxonomy",
                _row_numbers(mismatch),
            )


def validate_relationships(
    datasets: Mapping[str, pd.DataFrame],
    report: ValidationReport,
) -> None:
    news = datasets["news_records"]
    organization_links = datasets["record_organization_mappings"]
    technology_links = datasets["record_technology_mappings"]
    verification = datasets["verification_records"]

    news_ids = set(news["Record ID"])

    for dataset_name, frame in (
        ("record_organization_mappings", organization_links),
        ("record_technology_mappings", technology_links),
        ("verification_records", verification),
    ):
        if "Record ID" not in frame.columns:
            continue

        missing_records = news_ids - set(frame["Record ID"])

        if missing_records:
            report.add(
                Severity.CRITICAL,
                "incomplete-record-coverage",
                f"{dataset_name} does not cover every news record.",
                dataset_name,
            )

    if "Claim ID" in verification.columns:
        derived_record_ids = verification["Claim ID"].str.rsplit(
            "-C",
            n=1,
        ).str[0]
        mismatch = (
            verification["Record ID"].notna()
            & derived_record_ids.notna()
            & (verification["Record ID"] != derived_record_ids)
        )

        if mismatch.any():
            report.add(
                Severity.CRITICAL,
                "claim-record-mismatch",
                "Claim IDs do not match their associated Record IDs.",
                "verification_records",
                _row_numbers(mismatch),
            )

    if {"Record ID", "Organisation ID"}.issubset(
        organization_links.columns
    ):
        duplicate_links = organization_links.duplicated(
            subset=["Record ID", "Organisation ID"],
            keep=False,
        )

        if duplicate_links.any():
            report.add(
                Severity.CRITICAL,
                "duplicate-organization-link",
                "Duplicate record-organization relationships found.",
                "record_organization_mappings",
                _row_numbers(duplicate_links),
            )

    if {"Record ID", "Technology ID"}.issubset(
        technology_links.columns
    ):
        duplicate_links = technology_links.duplicated(
            subset=["Record ID", "Technology ID"],
            keep=False,
        )

        if duplicate_links.any():
            report.add(
                Severity.CRITICAL,
                "duplicate-technology-link",
                "Duplicate record-technology relationships found.",
                "record_technology_mappings",
                _row_numbers(duplicate_links),
            )


def validate_evidence(
    datasets: Mapping[str, pd.DataFrame],
    report: ValidationReport,
) -> None:
    news = datasets["news_records"]
    mappings = datasets["record_technology_mappings"]

    if not {"Record ID", "Evidence"}.issubset(mappings.columns):
        return

    evidence = mappings["Evidence"]
    missing_evidence = evidence.isna() | evidence.map(
        lambda value: isinstance(value, str) and not value.strip()
    )

    if missing_evidence.any():
        report.add(
            Severity.CRITICAL,
            "missing-evidence",
            "Technology assignments do not contain evidence.",
            "record_technology_mappings",
            _row_numbers(missing_evidence),
        )

    evidence_fields = [
        column
        for column in [
            "Technology Type",
            "Headline",
            "Development Status",
        ]
        if column in news.columns
    ]

    if not evidence_fields:
        return

    indexed_news = news.set_index("Record ID")
    unmatched_rows: list[int] = []

    for position, assignment in mappings.iterrows():
        record_id = assignment["Record ID"]

        if record_id not in indexed_news.index:
            continue

        record = indexed_news.loc[record_id]
        evidence_text = str(assignment["Evidence"]).strip().casefold()
        located = any(
            evidence_text in str(record[column]).casefold()
            for column in evidence_fields
        )

        if not located:
            unmatched_rows.append(int(position + 2))

    if unmatched_rows:
        report.add(
            Severity.CRITICAL,
            "evidence-not-located",
            "Evidence text could not be located in the source record.",
            "record_technology_mappings",
            unmatched_rows,
        )

    source_columns = [
        "Primary Source URL",
        "Supporting Source URL",
    ]
    missing_sources = news[source_columns].isna() | news[
        source_columns
    ].apply(
        lambda column: column.map(
            lambda value: isinstance(value, str) and not value.strip()
        )
    )

    if missing_sources["Primary Source URL"].any():
        report.add(
            Severity.CRITICAL,
            "missing-primary-source",
            "News records do not have a primary source URL.",
            "news_records",
            _row_numbers(missing_sources["Primary Source URL"]),
        )

    report.add(
        Severity.INFO,
        "source-verification-separate",
        "Evidence location does not establish source verification or "
        "classification correctness.",
    )


def validate_dates(
    datasets: Mapping[str, pd.DataFrame],
    report: ValidationReport,
) -> None:
    news = datasets["news_records"]

    for column in ["Announcement Date", "Publication Date"]:
        if column not in news.columns:
            continue

        parsed = pd.to_datetime(news[column], errors="coerce")
        invalid = parsed.isna()

        if invalid.any():
            report.add(
                Severity.CRITICAL,
                "invalid-date",
                f"{column} contains invalid dates.",
                "news_records",
                _row_numbers(invalid),
            )

    if {
        "Announcement Date",
        "Publication Date",
    }.issubset(news.columns):
        announcement = pd.to_datetime(
            news["Announcement Date"],
            errors="coerce",
        )
        publication = pd.to_datetime(
            news["Publication Date"],
            errors="coerce",
        )
        inconsistent = (
            announcement.notna()
            & publication.notna()
            & (publication < announcement)
        )

        if inconsistent.any():
            report.add(
                Severity.CRITICAL,
                "publication-before-announcement",
                "Publication dates precede announcement dates.",
                "news_records",
                _row_numbers(inconsistent),
            )


def validate_analytical_reconciliation(
    datasets: Mapping[str, pd.DataFrame],
    report: ValidationReport,
) -> None:
    news = datasets["news_records"]
    organization_links = datasets["record_organization_mappings"]
    technology_links = datasets["record_technology_mappings"]

    if {"Record ID", "Organisation ID"}.issubset(
        organization_links.columns
    ):
        organization_counts = organization_links.groupby(
            "Record ID"
        )["Organisation ID"].nunique()
        expected = len(organization_links)
        actual = int(organization_counts.sum())

        if actual != expected:
            report.add(
                Severity.CRITICAL,
                "organization-reconciliation-mismatch",
                "Organization relationship counts do not reconcile.",
                "record_organization_mappings",
            )

    if {"Record ID", "Technology ID"}.issubset(
        technology_links.columns
    ):
        technology_counts = technology_links.groupby(
            "Record ID"
        )["Technology ID"].nunique()

        if int(technology_counts.sum()) != len(technology_links):
            report.add(
                Severity.CRITICAL,
                "technology-reconciliation-mismatch",
                "Technology relationship counts do not reconcile.",
                "record_technology_mappings",
            )

    if len(news) == 0:
        report.add(
            Severity.CRITICAL,
            "empty-news-dataset",
            "The news dataset has no records.",
            "news_records",
        )


def validate_all(
    datasets: Mapping[str, pd.DataFrame],
) -> ValidationReport:
    report = ValidationReport()

    validate_dataset_structure(datasets, report)
    validate_identifier_formats(datasets, report)
    validate_controlled_values(datasets, report)
    validate_relationships(datasets, report)
    validate_evidence(datasets, report)
    validate_dates(datasets, report)
    validate_analytical_reconciliation(datasets, report)

    return report
