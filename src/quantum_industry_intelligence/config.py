from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True)
class ProjectPaths:
    root: Path
    raw_data: Path
    processed_data: Path
    reference_data: Path
    raw_news_workbook: Path
    cleaned_news_workbook: Path
    technology_taxonomy: Path
    technology_mappings: Path
    organizations: Path
    record_organization_mappings: Path

    @classmethod
    def from_root(cls, root: Path) -> "ProjectPaths":
        root = root.resolve()
        raw_data = root / "data" / "raw"
        processed_data = root / "data" / "processed"
        reference_data = root / "data" / "reference"

        return cls(
            root=root,
            raw_data=raw_data,
            processed_data=processed_data,
            reference_data=reference_data,
            raw_news_workbook=(
                raw_data / "quantum_industry_intelligence_dataset.xlsx"
            ),
            cleaned_news_workbook=(
                processed_data / "quantum_news_cleaned.xlsx"
            ),
            technology_taxonomy=(
                reference_data / "technology_taxonomy.csv"
            ),
            technology_mappings=(
                reference_data / "technology_mappings.csv"
            ),
            organizations=(
                reference_data / "organizations.csv"
            ),
            record_organization_mappings=(
                reference_data / "record_organization_mappings.csv"
            ),
        )


PROJECT_PATHS = ProjectPaths.from_root(
    Path(__file__).resolve().parents[2]
)

