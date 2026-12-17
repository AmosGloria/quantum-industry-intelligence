import unittest

import pandas as pd

from quantum_industry_intelligence.config import PROJECT_PATHS
from quantum_industry_intelligence.data_access import load_csv, load_workbook
from quantum_industry_intelligence.models.dataset_contracts import (
    DATASET_CONTRACTS,
)


class DatasetContractTests(unittest.TestCase):
    def test_physical_datasets_match_declared_columns(self) -> None:
        workbook = load_workbook(
            PROJECT_PATHS.cleaned_news_workbook,
            [
                "News_Dataset",
                "Verification_Log",
                "Category_Guide",
                "Data_Quality_Audit",
            ],
        )
        csvs = {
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

        dataset_frames = {
            "news_records": workbook["News_Dataset"],
            "verification_records": workbook["Verification_Log"],
            "industry_categories": workbook["Category_Guide"],
            "data_quality_audit": workbook["Data_Quality_Audit"],
            **csvs,
        }

        for dataset_name, contract in DATASET_CONTRACTS.items():
            frame = dataset_frames[dataset_name]
            expected_columns = [
                column.name for column in contract.columns
            ]

            self.assertEqual(
                frame.columns.tolist(),
                expected_columns,
                dataset_name,
            )

    def test_primary_keys_are_unique(self) -> None:
        news = pd.read_excel(
            PROJECT_PATHS.cleaned_news_workbook,
            sheet_name="News_Dataset",
        )
        organizations = load_csv(PROJECT_PATHS.organizations)
        organization_links = load_csv(
            PROJECT_PATHS.record_organization_mappings
        )

        self.assertTrue(news["Record ID"].is_unique)
        self.assertTrue(organizations["Organisation ID"].is_unique)
        self.assertFalse(
            organization_links.duplicated(
                subset=["Record ID", "Organisation ID"]
            ).any()
        )


if __name__ == "__main__":
    unittest.main()
