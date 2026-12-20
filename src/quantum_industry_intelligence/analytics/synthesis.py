from __future__ import annotations

import pandas as pd


def _first_row(frame: pd.DataFrame) -> dict[str, object]:
    if frame.empty:
        return {}
    return frame.iloc[0].to_dict()


def build_intelligence_synthesis(
    news_records: pd.DataFrame,
    industry_distribution: pd.DataFrame,
    organization_activity: pd.DataFrame,
    technology_distribution: pd.DataFrame,
    geographical_distribution: pd.DataFrame,
    funding_summary: pd.DataFrame,
    associations: pd.DataFrame,
    coverage_report: dict[str, object],
) -> tuple[pd.DataFrame, dict[str, object]]:
    signals: list[dict[str, object]] = []

    record_count = int(news_records["Record ID"].nunique())
    organization_count = int(associations["Organisation ID"].nunique())
    technology_count = int(associations["Technology ID"].nunique())

    leading_category = _first_row(industry_distribution)
    if leading_category:
        signals.append({
            "Signal ID": "synthesis-category-lead",
            "Domain": "Industry activity",
            "Signal": (
                f"{leading_category['Primary Category']} is the largest "
                f"reported category with "
                f"{leading_category['Record_Count']} records "
                f"({leading_category['Percentage (%)']}%)."
            ),
            "Evidence Basis": "Pipeline industry_category_distribution",
            "Confidence": "Descriptive",
            "Limitations": "Pilot coverage; categories are not global shares.",
        })

    leading_organization = _first_row(organization_activity)
    if leading_organization:
        signals.append({
            "Signal ID": "synthesis-organization-lead",
            "Domain": "Organization activity",
            "Signal": (
                f"{leading_organization['Organisation Name']} has the largest "
                f"record association count in the pilot "
                f"({leading_organization['Associated_Records']} records)."
            ),
            "Evidence Basis": "Organization-record mappings and source records",
            "Confidence": "Descriptive",
            "Limitations": "Association does not establish direct attribution.",
        })

    leading_technology = _first_row(technology_distribution)
    if leading_technology:
        signals.append({
            "Signal ID": "synthesis-technology-lead",
            "Domain": "Technology activity",
            "Signal": (
                f"{leading_technology['Technology Label']} leads its technology "
                f"dimension in record associations "
                f"({leading_technology['Associated_Records']} records)."
            ),
            "Evidence Basis": "Technology mappings and taxonomy",
            "Confidence": "Descriptive",
            "Limitations": "One record may contain several technology assignments.",
        })

    leading_location = _first_row(
        geographical_distribution.sort_values(
            ["Record_Count", "Standardised Country"],
            ascending=[False, True],
        )
    )
    if leading_location:
        signals.append({
            "Signal ID": "synthesis-geography-lead",
            "Domain": "Geography",
            "Signal": (
                f"{leading_location['Standardised Country']} is the leading "
                f"country-category location in the pilot "
                f"({leading_location['Record_Count']} records)."
            ),
            "Evidence Basis": "Standardized source-country fields",
            "Confidence": "Descriptive",
            "Limitations": "Country reflects reporting context, not activity scope.",
        })

    funding_row = _first_row(funding_summary)
    if funding_row:
        signals.append({
            "Signal ID": "synthesis-funding-posture",
            "Domain": "Funding",
            "Signal": (
                f"{funding_row['Funding_Records']} funding records represent "
                f"{funding_row['Funding_Share (%)']}% of the pilot."
            ),
            "Evidence Basis": "Primary category and organization funding links",
            "Confidence": "Descriptive",
            "Limitations": "Structured funding amounts are unavailable.",
        })

    signals.append({
        "Signal ID": "synthesis-dataset-scale",
        "Domain": "Dataset scale",
        "Signal": (
            f"The current pilot contains {record_count} records, "
            f"{organization_count} organizations, and "
            f"{technology_count} technologies with associations."
        ),
        "Evidence Basis": "Validated cleaned dataset and controlled mappings",
        "Confidence": "High",
        "Limitations": "This is a pilot, not comprehensive global coverage.",
    })

    frame = pd.DataFrame(signals)
    report = {
        "status": "success",
        "scope": "evidence-linked descriptive synthesis",
        "record_count": record_count,
        "organization_count": organization_count,
        "technology_count": technology_count,
        "signal_count": len(frame),
        "signals": frame.to_dict(orient="records"),
        "unsupported_claims": [
            "No direct organization attribution claim is inferred.",
            "No investment amount ranking is produced.",
            "No forecast or global-market-share claim is produced.",
        ],
        "coverage_status": coverage_report.get("coverage", {}),
        "limitations": coverage_report.get("limitations", []),
    }
    return frame, report
