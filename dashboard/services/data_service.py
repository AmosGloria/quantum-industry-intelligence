from dataclasses import dataclass
import hashlib
import json
from pathlib import Path

import pandas as pd

from quantum_industry_intelligence.config import PROJECT_PATHS


@dataclass(frozen=True)
class DashboardFilters:
    category: str | None = None
    country: str | None = None
    organization: str | None = None
    technology: str | None = None
    dimension: str | None = None
    attribution_type: str | None = None


def load_dashboard_metadata(
    analytical_directory: str | Path | None = None,
) -> dict[str, object]:
    directory = (
        Path(analytical_directory)
        if analytical_directory is not None
        else PROJECT_PATHS.root / "data" / "analytical"
    )
    manifest_path = directory / "pipeline_manifest.json"

    if not manifest_path.is_file():
        raise FileNotFoundError(
            "Dashboard pipeline manifest is missing: "
            "pipeline_manifest.json"
        )

    manifest = json.loads(
        manifest_path.read_text(encoding="utf-8")
    )

    if manifest.get("status") != "success":
        raise ValueError("Dashboard pipeline manifest does not report success.")

    output_hashes = manifest.get("output_files")

    if not isinstance(output_hashes, dict):
        raise ValueError("Dashboard pipeline manifest has invalid output hashes.")

    mismatched = []

    for file_name, expected_hash in output_hashes.items():
        output_path = directory / file_name

        if not output_path.is_file():
            mismatched.append(f"{file_name}: missing")
            continue

        actual_hash = hashlib.sha256(
            output_path.read_bytes()
        ).hexdigest()

        if actual_hash != expected_hash:
            mismatched.append(f"{file_name}: hash mismatch")

    if mismatched:
        raise ValueError(
            "Dashboard analytical outputs failed provenance validation: "
            f"{mismatched}"
        )

    coverage_path = directory / "coverage_report.json"
    validation_path = (
        PROJECT_PATHS.root / "reports" / "validation_report.json"
    )

    if not coverage_path.is_file():
        raise FileNotFoundError(
            "Dashboard coverage report is missing: coverage_report.json"
        )

    if not validation_path.is_file():
        raise FileNotFoundError(
            "Dashboard validation report is missing: validation_report.json"
        )

    return {
        "manifest": manifest,
        "coverage": json.loads(
            coverage_path.read_text(encoding="utf-8")
        ),
        "validation": json.loads(
            validation_path.read_text(encoding="utf-8")
        ),
    }


def load_dashboard_data(
    analytical_directory: str | Path | None = None,
) -> dict[str, pd.DataFrame]:
    directory = (
        Path(analytical_directory)
        if analytical_directory is not None
        else PROJECT_PATHS.root / "data" / "analytical"
    )

    required_files = {
        "news": "news_records.csv",
        "associations": "associations.csv",
        "profiles": "profiles.csv",
        "partnerships": "partnerships.csv",
        "industry_categories": "industry_category_distribution.csv",
        "organization_activity": "organization_activity.csv",
        "technology_distribution": "technology_distribution.csv",
        "category_technology": "category_technology_distribution.csv",
        "geography": "geographical_distribution.csv",
        "announcement_temporal": "announcement_temporal_distribution.csv",
        "publication_temporal": "publication_temporal_distribution.csv",
        "funding_summary": "funding_summary.csv",
        "funding_organizations": "funding_organizations.csv",
        "evidence_sensitivity": "evidence_and_sensitivity.csv",
        "sensitivity": "sensitivity.csv",
        "intelligence_synthesis": "intelligence_synthesis.csv",
    }

    missing = [
        file_name
        for file_name in required_files.values()
        if not (directory / file_name).is_file()
    ]

    if missing:
        raise FileNotFoundError(
            f"Dashboard analytical outputs are missing: {missing}"
        )

    load_dashboard_metadata(directory)

    return {
        name: pd.read_csv(directory / file_name)
        for name, file_name in required_files.items()
    }


def filter_records(
    records: pd.DataFrame,
    filters: DashboardFilters,
) -> pd.DataFrame:
    result = records.copy()

    selections = (
        ("Primary Category", filters.category),
        ("Country", filters.country),
        ("Organisation Name", filters.organization),
        ("Technology Label", filters.technology),
        ("Dimension", filters.dimension),
        ("Attribution Type", filters.attribution_type),
    )

    for column, selected_value in selections:
        if selected_value is not None and column in result.columns:
            result = result[result[column] == selected_value]

    return result


def filter_associations(
    associations: pd.DataFrame,
    filters: DashboardFilters,
) -> pd.DataFrame:
    return filter_records(associations, filters)


def get_filter_options(
    data: dict[str, pd.DataFrame],
) -> dict[str, list[str]]:
    associations = data["associations"]
    news = data["news"]

    option_sources = {
        "categories": (
            associations["Primary Category"]
            if "Primary Category" in associations.columns
            else news["Primary Category"]
        ),
        "countries": news["Country"],
        "organizations": associations["Organisation Name"],
        "technologies": associations["Technology Label"],
        "dimensions": associations["Dimension"],
        "attribution_types": associations["Attribution Type"],
    }

    return {
        name: sorted(values.dropna().astype(str).unique().tolist())
        for name, values in option_sources.items()
    }


def apply_filters(
    frame: pd.DataFrame,
    filters: DashboardFilters,
) -> pd.DataFrame:
    result = frame.copy()
    field_filters = (
        ("Primary Category", filters.category),
        ("Country", filters.country),
        ("Organisation Name", filters.organization),
        ("Technology Label", filters.technology),
        ("Dimension", filters.dimension),
        ("Attribution Type", filters.attribution_type),
    )

    for column, value in field_filters:
        if value is not None and column in result.columns:
            result = result[result[column] == value]

    if filters.country is not None and "Standardised Country" in result.columns:
        result = result[
            result["Standardised Country"] == filters.country
        ]

    return result


def filter_news_records(
    news: pd.DataFrame,
    associations: pd.DataFrame,
    filters: DashboardFilters,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    filtered_associations = apply_filters(associations, filters)
    filtered_news = apply_filters(news, filters)

    if any(
        (
            filters.organization,
            filters.technology,
            filters.dimension,
            filters.attribution_type,
        )
    ):
        record_ids = set(
            filtered_associations["Record ID"].dropna()
        )
        filtered_news = filtered_news[
            filtered_news["Record ID"].isin(record_ids)
        ]

    return filtered_news, filtered_associations
