import unittest

import pandas as pd

from quantum_industry_intelligence.analytics.organization_technology import (
    ATTRIBUTION_DIRECT,
    ATTRIBUTION_PARTNERSHIP_LEVEL,
    ATTRIBUTION_RECORD_LEVEL,
    build_organization_technology_associations,
    build_organization_technology_outputs,
    build_organization_technology_profiles,
    build_partnership_technology_associations,
    build_sensitivity_distribution,
    validate_organization_technology_associations,
)
from quantum_industry_intelligence.config import PROJECT_PATHS
from quantum_industry_intelligence.data_access import load_csv, load_workbook


class OrganizationTechnologyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        workbook = load_workbook(
            PROJECT_PATHS.cleaned_news_workbook,
            ["News_Dataset"],
        )
        cls.news = workbook["News_Dataset"]
        cls.organizations = load_csv(PROJECT_PATHS.organizations)
        cls.organization_links = load_csv(
            PROJECT_PATHS.record_organization_mappings
        )
        cls.taxonomy = load_csv(PROJECT_PATHS.technology_taxonomy)
        cls.technology_links = load_csv(
            PROJECT_PATHS.technology_mappings
        )

    def test_current_relationship_expansion_matches_dynamic_count(
        self,
    ) -> None:
        associations = build_organization_technology_associations(
            self.organization_links,
            self.technology_links,
            self.news,
            self.organizations,
            self.taxonomy,
        )
        expected = (
            self.organization_links.groupby("Record ID")[
                "Organisation ID"
            ].nunique()
            * self.technology_links.groupby("Record ID")[
                "Technology ID"
            ].nunique()
        ).sum()

        self.assertEqual(len(associations), int(expected))
        self.assertEqual(associations["Record ID"].nunique(), 25)
        self.assertFalse(
            associations.duplicated(
                subset=[
                    "Record ID",
                    "Organisation ID",
                    "Technology ID",
                    "Attribution Type",
                ]
            ).any()
        )

    def test_attribution_types_preserve_record_and_partnership_scope(
        self,
    ) -> None:
        associations = build_organization_technology_associations(
            self.organization_links,
            self.technology_links,
            self.news,
            self.organizations,
            self.taxonomy,
        )

        partnership_ids = set(
            self.news.loc[
                self.news["Primary Category"] == "Partnerships",
                "Record ID",
            ]
        )
        partnership = associations[
            associations["Record ID"].isin(partnership_ids)
        ]
        non_partnership = associations[
            ~associations["Record ID"].isin(partnership_ids)
        ]

        self.assertEqual(
            set(partnership["Attribution Type"]),
            {ATTRIBUTION_PARTNERSHIP_LEVEL},
        )
        self.assertEqual(
            set(non_partnership["Attribution Type"]),
            {ATTRIBUTION_RECORD_LEVEL},
        )

    def test_profiles_and_sensitivity_are_reconciled(self) -> None:
        associations = build_organization_technology_associations(
            self.organization_links,
            self.technology_links,
            self.news,
            self.organizations,
            self.taxonomy,
        )
        profiles = build_organization_technology_profiles(associations)
        sensitivity = build_sensitivity_distribution(associations)

        self.assertEqual(
            profiles["Technology_Associations"].sum(),
            len(associations),
        )
        self.assertEqual(
            sensitivity["Associations"].sum(),
            len(associations),
        )

    def test_partnership_output_is_subset_of_associations(self) -> None:
        associations = build_organization_technology_associations(
            self.organization_links,
            self.technology_links,
            self.news,
            self.organizations,
            self.taxonomy,
        )
        partnerships = build_partnership_technology_associations(
            associations
        )

        self.assertEqual(
            len(partnerships),
            int(
                (
                    associations["Attribution Type"]
                    == ATTRIBUTION_PARTNERSHIP_LEVEL
                ).sum()
            ),
        )
        self.assertEqual(
            partnerships["Record ID"].nunique(),
            8,
        )

    def test_direct_attribution_is_rejected_until_org_specific_evidence_exists(
        self,
    ) -> None:
        associations = build_organization_technology_associations(
            self.organization_links,
            self.technology_links,
            self.news,
            self.organizations,
            self.taxonomy,
        )
        associations.loc[
            associations.index[0],
            "Attribution Type",
        ] = ATTRIBUTION_DIRECT

        with self.assertRaisesRegex(
            ValueError,
            "Direct organization-specific attribution",
        ):
            validate_organization_technology_associations(
                associations,
                self.organization_links,
                self.technology_links,
                self.news,
            )

    def test_outputs_include_required_dimensions(self) -> None:
        outputs = build_organization_technology_outputs(
            self.organization_links,
            self.technology_links,
            self.news,
            self.organizations,
            self.taxonomy,
        )

        for dimension in self.taxonomy["Dimension"].unique():
            self.assertIn(f"dimension_{dimension}", outputs)

        self.assertIn("associations", outputs)
        self.assertIn("profiles", outputs)
        self.assertIn("partnerships", outputs)
        self.assertIn("sensitivity", outputs)
        self.assertIn("validation", outputs)


if __name__ == "__main__":
    unittest.main()
