from pathlib import Path

import pandas as pd

from quantum_industry_intelligence.analytics.organization_technology import (
    build_organization_technology_outputs,
)
from quantum_industry_intelligence.config import PROJECT_PATHS
from quantum_industry_intelligence.data_access import load_csv, load_workbook
from quantum_industry_intelligence.serialization import write_csv
from quantum_industry_intelligence.validation.pipeline import run_validation

def load_analysis_inputs() -> dict[str, pd.DataFrame]:
    workbook = load_workbook(
        PROJECT_PATHS.cleaned_news_workbook,
        ["News_Dataset"],
    )

    return {
        "news_records": workbook["News_Dataset"],
        "organizations": load_csv(PROJECT_PATHS.organizations),
        "record_organization_mappings": load_csv(
            PROJECT_PATHS.record_organization_mappings
        ),
        "technology_taxonomy": load_csv(
            PROJECT_PATHS.technology_taxonomy
        ),
        "record_technology_mappings": load_csv(
            PROJECT_PATHS.technology_mappings
        ),
    }


def run_organization_technology_analysis(
    output_directory: str | Path | None = None,
) -> dict[str, pd.DataFrame | dict[str, int]]:
    validation = run_validation()

    if not validation.is_valid:
        raise ValueError(
            "Validation failed; organization-technology analysis cannot run."
        )

    inputs = load_analysis_inputs()
    outputs = build_organization_technology_outputs(
        inputs["record_organization_mappings"],
        inputs["record_technology_mappings"],
        inputs["news_records"],
        inputs["organizations"],
        inputs["technology_taxonomy"],
    )

    if output_directory is not None:
        output_path = Path(output_directory)
        output_path.mkdir(parents=True, exist_ok=True)

        for name, output in outputs.items():
            if isinstance(output, pd.DataFrame):
                write_csv(output, output_path / f"{name}.csv")

    return outputs


def main() -> None:
    outputs = run_organization_technology_analysis(
        PROJECT_PATHS.root / "data" / "analytical"
    )
    validation = outputs["validation"]

    print(
        "Organization-technology analysis complete: "
        f"{validation['associations']} associations across "
        f"{validation['unique_records']} records."
    )
    print(
        "Attribution: "
        f"{validation['record_level']} record-level, "
        f"{validation['partnership_level']} partnership-level, "
        f"{validation['direct']} direct."
    )


if __name__ == "__main__":
    main()
