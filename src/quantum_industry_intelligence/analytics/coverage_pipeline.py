import pandas as pd

from quantum_industry_intelligence.analytics.coverage import (
    build_category_technology_distribution,
    build_coverage_report,
    build_evidence_and_sensitivity,
    build_funding_intelligence,
    build_geographical_distribution,
    build_industry_category_distribution,
    build_organization_activity,
    build_temporal_distribution,
    build_technology_distribution,
    write_coverage_outputs,
)
from quantum_industry_intelligence.analytics.organization_technology import (
    build_organization_technology_associations,
)
from quantum_industry_intelligence.config import PROJECT_PATHS
from quantum_industry_intelligence.data_access import load_csv, load_workbook
from quantum_industry_intelligence.validation.pipeline import run_validation


def load_coverage_inputs() -> dict[str, pd.DataFrame]:
    workbook = load_workbook(
        PROJECT_PATHS.cleaned_news_workbook,
        ["News_Dataset", "Verification_Log", "Category_Guide"],
    )

    return {
        "news_records": workbook["News_Dataset"],
        "verification_records": workbook["Verification_Log"],
        "categories": workbook["Category_Guide"],
        "organizations": load_csv(PROJECT_PATHS.organizations),
        "organization_links": load_csv(
            PROJECT_PATHS.record_organization_mappings
        ),
        "technology_taxonomy": load_csv(
            PROJECT_PATHS.technology_taxonomy
        ),
        "technology_links": load_csv(
            PROJECT_PATHS.technology_mappings
        ),
    }


def run_coverage_audit() -> tuple[
    dict[str, pd.DataFrame],
    dict[str, object],
]:
    validation = run_validation()

    if not validation.is_valid:
        raise ValueError("Validation failed; coverage audit cannot run.")

    inputs = load_coverage_inputs()
    organization_technology = build_organization_technology_associations(
        inputs["organization_links"],
        inputs["technology_links"],
        inputs["news_records"],
        inputs["organizations"],
        inputs["technology_taxonomy"],
    )
    announcement, publication = build_temporal_distribution(
        inputs["news_records"]
    )
    funding_records, funding_summary, funding_organizations = (
        build_funding_intelligence(
        inputs["news_records"],
        inputs["organization_links"],
        inputs["organizations"],
        )
    )

    outputs = {
        "industry_category_distribution": (
            build_industry_category_distribution(
                inputs["news_records"],
                inputs["categories"],
            )
        ),
        "organization_activity": build_organization_activity(
            inputs["organization_links"],
            inputs["organizations"],
            organization_technology,
        ),
        "technology_distribution": build_technology_distribution(
            inputs["technology_links"],
            inputs["technology_taxonomy"],
        ),
        "category_technology_distribution": (
            build_category_technology_distribution(
                organization_technology
            )
        ),
        "geographical_distribution": build_geographical_distribution(
            inputs["news_records"]
        ),
        "announcement_temporal_distribution": announcement,
        "publication_temporal_distribution": publication,
        "funding_records": funding_records,
        "funding_summary": funding_summary,
        "funding_organizations": funding_organizations,
        "evidence_and_sensitivity": build_evidence_and_sensitivity(
            inputs["news_records"],
            inputs["technology_links"],
        ),
    }
    report = build_coverage_report(
        inputs["news_records"],
        inputs["verification_records"],
        inputs["technology_links"],
        inputs["organization_links"],
        organization_technology,
    )

    return outputs, report


def main() -> None:
    outputs, report = run_coverage_audit()
    output_directory = PROJECT_PATHS.root / "data" / "analytical"
    write_coverage_outputs(outputs, report, output_directory)

    print(
        "Coverage audit complete: "
        f"{report['dataset']['news_records']} records, "
        f"{report['dataset']['organization_technology_associations']} "
        "organization-technology associations."
    )
    print(f"Outputs: {output_directory}")


if __name__ == "__main__":
    main()
