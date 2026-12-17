import json
from pathlib import Path

import pandas as pd

from quantum_industry_intelligence.standardization import (
    standardize_countries,
)


def build_industry_category_distribution(
    news_records: pd.DataFrame,
    categories: pd.DataFrame,
) -> pd.DataFrame:
    distribution = (
        news_records.groupby("Primary Category", as_index=False)
        .agg(Record_Count=("Record ID", "nunique"))
    )
    distribution = (
        categories[["Primary Category"]]
        .merge(
            distribution,
            on="Primary Category",
            how="left",
            validate="one_to_one",
        )
        .fillna({"Record_Count": 0})
    )
    distribution["Record_Count"] = distribution[
        "Record_Count"
    ].astype(int)
    distribution["Percentage (%)"] = (
        distribution["Record_Count"] / len(news_records) * 100
    ).round(2)
    return distribution.sort_values(
        ["Record_Count", "Primary Category"],
        ascending=[False, True],
    ).reset_index(drop=True)


def build_organization_activity(
    organization_links: pd.DataFrame,
    organizations: pd.DataFrame,
    organization_technology: pd.DataFrame,
) -> pd.DataFrame:
    activity = (
        organization_links.groupby("Organisation ID", as_index=False)
        .agg(Associated_Records=("Record ID", "nunique"))
        .merge(
            organizations,
            on="Organisation ID",
            how="right",
            validate="many_to_one",
        )
        .fillna({"Associated_Records": 0})
    )
    activity["Associated_Records"] = activity[
        "Associated_Records"
    ].astype(int)

    technology_activity = (
        organization_technology.groupby(
            "Organisation ID",
            as_index=False,
        )
        .agg(
            Technology_Associations=("Technology ID", "size"),
            Unique_Technologies=("Technology ID", "nunique"),
        )
    )

    activity = activity.merge(
        technology_activity,
        on="Organisation ID",
        how="left",
        validate="one_to_one",
    ).fillna(
        {
            "Technology_Associations": 0,
            "Unique_Technologies": 0,
        }
    )
    activity["Technology_Associations"] = activity[
        "Technology_Associations"
    ].astype(int)
    activity["Unique_Technologies"] = activity[
        "Unique_Technologies"
    ].astype(int)

    return activity.sort_values(
        ["Associated_Records", "Technology_Associations", "Organisation Name"],
        ascending=[False, False, True],
    ).reset_index(drop=True)


def build_technology_distribution(
    technology_links: pd.DataFrame,
    taxonomy: pd.DataFrame,
) -> pd.DataFrame:
    distribution = (
        technology_links.groupby(
            ["Technology ID", "Assignment Basis"],
            as_index=False,
        )
        .agg(Associated_Records=("Record ID", "nunique"))
        .merge(
            taxonomy[["Technology ID", "Dimension", "Technology Label"]],
            on="Technology ID",
            how="left",
            validate="many_to_one",
        )
    )
    return distribution.sort_values(
        ["Dimension", "Associated_Records", "Technology Label"],
        ascending=[True, False, True],
    ).reset_index(drop=True)


def build_geographical_distribution(
    news_records: pd.DataFrame,
) -> pd.DataFrame:
    standardized = standardize_countries(news_records)
    distribution = (
        standardized.groupby(
            ["Standardised Country", "Primary Category"],
            as_index=False,
        )
        .agg(Record_Count=("Record ID", "nunique"))
    )
    return distribution.sort_values(
        ["Record_Count", "Standardised Country", "Primary Category"],
        ascending=[False, True, True],
    ).reset_index(drop=True)


def build_temporal_distribution(
    news_records: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    temporal = news_records[
        [
            "Record ID",
            "Primary Category",
            "Announcement Date",
            "Publication Date",
        ]
    ].copy()

    temporal["Announcement Month"] = pd.to_datetime(
        temporal["Announcement Date"],
        errors="coerce",
    ).dt.to_period("M").astype("string")
    temporal["Publication Month"] = pd.to_datetime(
        temporal["Publication Date"],
        errors="coerce",
    ).dt.to_period("M").astype("string")

    announcement = (
        temporal.groupby(
            ["Announcement Month", "Primary Category"],
            as_index=False,
        )
        .agg(Record_Count=("Record ID", "nunique"))
        .rename(columns={"Announcement Month": "Month"})
    )
    publication = (
        temporal.groupby(
            ["Publication Month", "Primary Category"],
            as_index=False,
        )
        .agg(Record_Count=("Record ID", "nunique"))
        .rename(columns={"Publication Month": "Month"})
    )

    return (
        announcement.sort_values(
            ["Month", "Record_Count", "Primary Category"],
            ascending=[True, False, True],
        ).reset_index(drop=True),
        publication.sort_values(
            ["Month", "Record_Count", "Primary Category"],
            ascending=[True, False, True],
        ).reset_index(drop=True),
    )


def build_funding_intelligence(
    news_records: pd.DataFrame,
    organization_links: pd.DataFrame,
    organizations: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    funding = news_records[
        news_records["Primary Category"] == "Funding & Investment"
    ].copy()

    summary = pd.DataFrame(
        [
            {
                "Funding_Records": funding["Record ID"].nunique(),
                "Funding_Share (%)": round(
                    funding["Record ID"].nunique()
                    / news_records["Record ID"].nunique()
                    * 100,
                    2,
                ),
                "Structured_Funding_Amounts": 0,
                "Amount_Analysis_Available": False,
            }
        ]
    )

    funding_organizations = (
        organization_links[
            organization_links["Record ID"].isin(funding["Record ID"])
        ]
        .merge(
            organizations,
            on="Organisation ID",
            how="left",
            validate="many_to_one",
        )
        .groupby("Organisation Name", as_index=False)
        .agg(Funding_Records=("Record ID", "nunique"))
        .sort_values(
            ["Funding_Records", "Organisation Name"],
            ascending=[False, True],
        )
        .reset_index(drop=True)
    )

    return funding, summary, funding_organizations


def build_evidence_and_sensitivity(
    news_records: pd.DataFrame,
    technology_links: pd.DataFrame,
) -> pd.DataFrame:
    evidence_fields = [
        "Technology Type",
        "Headline",
        "Development Status",
    ]
    indexed_news = news_records.set_index("Record ID")

    rows = []
    for _, assignment in technology_links.iterrows():
        record = indexed_news.loc[assignment["Record ID"]]
        evidence = str(assignment["Evidence"]).strip().casefold()
        located = any(
            evidence in str(record[field]).casefold()
            for field in evidence_fields
        )
        rows.append(
            {
                "Record ID": assignment["Record ID"],
                "Technology ID": assignment["Technology ID"],
                "Assignment Basis": assignment["Assignment Basis"],
                "Evidence Located": located,
            }
        )

    distribution = (
        pd.DataFrame(rows)
        .groupby(["Assignment Basis", "Evidence Located"], as_index=False)
        .agg(Assignments=("Technology ID", "size"))
    )
    return distribution.sort_values(
        ["Assignment Basis", "Evidence Located"],
        ascending=[True, False],
    ).reset_index(drop=True)


def build_category_technology_distribution(
    organization_technology: pd.DataFrame,
) -> pd.DataFrame:
    distribution = (
        organization_technology.groupby(
            ["Primary Category", "Dimension", "Technology Label"],
            as_index=False,
        )
        .agg(
            Associated_Records=("Record ID", "nunique"),
            Associations=("Technology ID", "size"),
        )
    )
    return distribution.sort_values(
        ["Associated_Records", "Associations", "Technology Label"],
        ascending=[False, False, True],
    ).reset_index(drop=True)


def build_coverage_report(
    news_records: pd.DataFrame,
    verification_records: pd.DataFrame,
    technology_links: pd.DataFrame,
    organization_links: pd.DataFrame,
    organization_technology: pd.DataFrame,
) -> dict[str, object]:
    development_statuses = news_records["Development Status"].nunique()
    evidence = build_evidence_and_sensitivity(
        news_records,
        technology_links,
    )

    return {
        "dataset": {
            "news_records": len(news_records),
            "verification_records": len(verification_records),
            "organization_links": len(organization_links),
            "technology_links": len(technology_links),
            "organization_technology_associations": len(
                organization_technology
            ),
        },
        "coverage": {
            "industry_categories": {
                "available": True,
                "records": len(news_records),
            },
            "organization_activity": {
                "available": True,
                "organizations": organization_links[
                    "Organisation ID"
                ].nunique(),
            },
            "technology_intelligence": {
                "available": True,
                "technology_labels": technology_links[
                    "Technology ID"
                ].nunique(),
            },
            "geographical_intelligence": {
                "available": True,
                "source_countries": news_records["Country"].nunique(),
            },
            "temporal_intelligence": {
                "available": True,
                "announcement_range": [
                    str(news_records["Announcement Date"].min().date()),
                    str(news_records["Announcement Date"].max().date()),
                ],
                "publication_range": [
                    str(news_records["Publication Date"].min().date()),
                    str(news_records["Publication Date"].max().date()),
                ],
            },
            "funding_intelligence": {
                "available": True,
                "funding_records": int(
                    (
                        news_records["Primary Category"]
                        == "Funding & Investment"
                    ).sum()
                ),
                "structured_amounts": False,
            },
            "evidence_and_sensitivity": {
                "available": True,
                "unlocated_evidence": int(
                    evidence.loc[
                        ~evidence["Evidence Located"],
                        "Assignments",
                    ].sum()
                    if (~evidence["Evidence Located"]).any()
                    else 0
                ),
            },
        },
        "limitations": [
            "Development Status is free-text and has "
            f"{development_statuses} distinct values; no standardized "
            "status distribution is inferred.",
            "Funding amounts are not structured fields; amount analysis is "
            "not reported.",
            "The pilot dataset is not comprehensive global industry coverage.",
            "Evidence location is not independent source verification.",
            "Organization type is not available as validated reference data.",
        ],
    }


def write_coverage_outputs(
    outputs: dict[str, pd.DataFrame],
    report: dict[str, object],
    output_directory: str | Path,
) -> None:
    output_path = Path(output_directory)
    output_path.mkdir(parents=True, exist_ok=True)

    for name, frame in outputs.items():
        frame.to_csv(output_path / f"{name}.csv", index=False)

    (output_path / "coverage_report.json").write_text(
        json.dumps(report, indent=2) + "\n",
        encoding="utf-8",
    )
