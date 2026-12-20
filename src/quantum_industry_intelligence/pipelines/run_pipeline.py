from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
from openpyxl import load_workbook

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
)
from quantum_industry_intelligence.analytics.coverage_pipeline import (
    load_coverage_inputs,
)
from quantum_industry_intelligence.analytics.organization_technology import (
    build_organization_technology_outputs,
)
from quantum_industry_intelligence.analytics.synthesis import (
    build_intelligence_synthesis,
)
from quantum_industry_intelligence.config import PROJECT_PATHS
from quantum_industry_intelligence.validation.pipeline import run_validation


INPUT_FILES = (
    PROJECT_PATHS.cleaned_news_workbook,
    PROJECT_PATHS.technology_taxonomy,
    PROJECT_PATHS.technology_mappings,
    PROJECT_PATHS.organizations,
    PROJECT_PATHS.record_organization_mappings,
)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def _write_csv_outputs(
    outputs: dict[str, pd.DataFrame],
    output_directory: Path,
) -> dict[str, str]:
    hashes: dict[str, str] = {}

    for name, frame in outputs.items():
        path = output_directory / f"{name}.csv"
        frame.to_csv(path, index=False)
        hashes[f"{name}.csv"] = _sha256(path)

    return hashes


def _add_source_hyperlink_targets(
    news_records: pd.DataFrame,
) -> pd.DataFrame:
    result = news_records.copy()
    workbook = load_workbook(
        PROJECT_PATHS.cleaned_news_workbook,
        data_only=True,
    )
    sheet = workbook["News_Dataset"]
    headers = {
        cell.value: cell.column
        for cell in sheet[1]
        if cell.value is not None
    }
    record_id_column = headers["Record ID"]
    target_by_record = {}

    for row_number in range(2, sheet.max_row + 1):
        record_id = sheet.cell(
            row=row_number,
            column=record_id_column,
        ).value

        if record_id not in set(result["Record ID"]):
            continue

        target_by_record[record_id] = {}

        for column_name in [
            "Primary Source URL",
            "Supporting Source URL",
        ]:
            cell = sheet.cell(
                row=row_number,
                column=headers[column_name],
            )
            target_by_record[record_id][column_name] = (
                cell.hyperlink.target
                if cell.hyperlink is not None
                else cell.value
            )

    for column_name in [
        "Primary Source URL",
        "Supporting Source URL",
    ]:
        label_column = f"{column_name} Label"
        result[label_column] = result[column_name]
        result[column_name] = result["Record ID"].map(
            lambda record_id: target_by_record.get(
                record_id,
                {},
            ).get(column_name)
        )

    workbook.close()
    return result


def _build_outputs() -> tuple[
    dict[str, pd.DataFrame],
    dict[str, object],
]:
    inputs = load_coverage_inputs()
    organization_technology = build_organization_technology_outputs(
        inputs["organization_links"],
        inputs["technology_links"],
        inputs["news_records"],
        inputs["organizations"],
        inputs["technology_taxonomy"],
    )
    associations = organization_technology["associations"]

    if not isinstance(associations, pd.DataFrame):
        raise TypeError("Organization-technology associations are invalid.")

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
        name: output
        for name, output in organization_technology.items()
        if isinstance(output, pd.DataFrame)
    }
    news_records = _add_source_hyperlink_targets(
        inputs["news_records"]
    )

    outputs.update(
        {
            "news_records": news_records,
            "industry_category_distribution": (
                build_industry_category_distribution(
                    inputs["news_records"],
                    inputs["categories"],
                )
            ),
            "organization_activity": build_organization_activity(
                inputs["organization_links"],
                inputs["organizations"],
                associations,
            ),
            "technology_distribution": build_technology_distribution(
                inputs["technology_links"],
                inputs["technology_taxonomy"],
            ),
            "category_technology_distribution": (
                build_category_technology_distribution(associations)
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
    )

    report = build_coverage_report(
        inputs["news_records"],
        inputs["verification_records"],
        inputs["technology_links"],
        inputs["organization_links"],
        associations,
    )

    synthesis_signals, synthesis_report = build_intelligence_synthesis(
        inputs["news_records"],
        outputs["industry_category_distribution"],
        outputs["organization_activity"],
        outputs["technology_distribution"],
        outputs["geographical_distribution"],
        outputs["funding_summary"],
        associations,
        report,
    )
    outputs["intelligence_synthesis"] = synthesis_signals
    report["intelligence_synthesis"] = synthesis_report

    return outputs, report


def build_run_manifest(
    outputs: dict[str, pd.DataFrame],
    report: dict[str, object],
    output_hashes: dict[str, str],
) -> dict[str, object]:
    input_hashes = {
        path.name: _sha256(path)
        for path in INPUT_FILES
    }

    return {
        "pipeline": "quantum-industry-intelligence",
        "status": "success",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "input_files": input_hashes,
        "output_files": output_hashes,
        "metrics": {
            "news_records": report["dataset"]["news_records"],
            "verification_records": report["dataset"][
                "verification_records"
            ],
            "organization_entities": int(
                outputs["organization_activity"]["Organisation ID"].nunique()
            ),
            "record_organization_relationships": report["dataset"][
                "organization_links"
            ],
            "technology_assignments": report["dataset"][
                "technology_links"
            ],
            "organization_technology_associations": report["dataset"][
                "organization_technology_associations"
            ],
            "funding_records": report["coverage"]["funding_intelligence"][
                "funding_records"
            ],
        },
        "coverage": report["coverage"],
        "limitations": report["limitations"],
    }


def run_pipeline(
    output_directory: str | Path | None = None,
) -> dict[str, object]:
    validation = run_validation()

    if not validation.is_valid:
        raise ValueError(
            "Validation failed; unified analytical pipeline cannot run."
        )

    outputs, report = _build_outputs()
    destination = (
        Path(output_directory)
        if output_directory is not None
        else PROJECT_PATHS.root / "data" / "analytical"
    )
    destination.parent.mkdir(parents=True, exist_ok=True)

    with TemporaryDirectory(
        prefix="qii-pipeline-",
        dir=destination.parent,
    ) as temporary_directory:
        staging_directory = Path(temporary_directory)
        staging_directory.mkdir(parents=True, exist_ok=True)
        output_hashes = _write_csv_outputs(outputs, staging_directory)

        coverage_path = staging_directory / "coverage_report.json"
        coverage_path.write_text(
            json.dumps(report, indent=2) + "\n",
            encoding="utf-8",
        )
        output_hashes["coverage_report.json"] = _sha256(coverage_path)
        synthesis_path = staging_directory / "intelligence_synthesis.json"
        synthesis_path.write_text(
            json.dumps(
                report["intelligence_synthesis"],
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        output_hashes["intelligence_synthesis.json"] = _sha256(
            synthesis_path
        )

        manifest = build_run_manifest(
            outputs,
            report,
            output_hashes,
        )
        manifest_path = staging_directory / "pipeline_manifest.json"
        manifest_path.write_text(
            json.dumps(manifest, indent=2) + "\n",
            encoding="utf-8",
        )

        destination.mkdir(parents=True, exist_ok=True)
        for path in sorted(staging_directory.iterdir()):
            path.replace(destination / path.name)

    return manifest


def main() -> None:
    manifest = run_pipeline()

    print(
        "Unified pipeline complete: "
        f"{manifest['metrics']['news_records']} records, "
        f"{manifest['metrics']['organization_technology_associations']} "
        "organization-technology associations."
    )
    print(
        "Outputs: "
        f"{PROJECT_PATHS.root / 'data' / 'analytical'}"
    )


if __name__ == "__main__":
    main()
