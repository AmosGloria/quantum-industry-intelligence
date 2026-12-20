import unittest

import pandas as pd

from quantum_industry_intelligence.analytics.coverage import (
    build_industry_category_distribution,
)
from quantum_industry_intelligence.analytics.coverage_pipeline import (
    load_coverage_inputs,
)
from quantum_industry_intelligence.analytics.organization_technology import (
    build_organization_technology_associations,
)


class DatasetExpansionRegressionTests(unittest.TestCase):
    def test_expansion_recalculates_metrics_without_hardcoding(self) -> None:
        inputs = load_coverage_inputs()
        expanded = inputs["news_records"].copy()
        first = expanded.iloc[0].copy()
        first["Record ID"] = "QII-REG-026"
        expanded = pd.concat([expanded, first.to_frame().T], ignore_index=True)

        distribution = build_industry_category_distribution(
            expanded,
            inputs["categories"],
        )
        organization_links = inputs["organization_links"].copy()
        sample_organization = organization_links.iloc[0].copy()
        sample_organization["Record ID"] = "QII-REG-026"
        organization_links = pd.concat(
            [organization_links, sample_organization.to_frame().T],
            ignore_index=True,
        )

        technology_links = inputs["technology_links"].copy()
        sample_technology = technology_links.iloc[0].copy()
        sample_technology["Record ID"] = "QII-REG-026"
        technology_links = pd.concat(
            [technology_links, sample_technology.to_frame().T],
            ignore_index=True,
        )

        associations = build_organization_technology_associations(
            organization_links,
            technology_links,
            expanded,
            inputs["organizations"],
            inputs["technology_taxonomy"],
        )

        self.assertEqual(expanded["Record ID"].nunique(), 26)
        self.assertEqual(distribution["Record_Count"].sum(), 26)
        self.assertGreaterEqual(len(associations), 1)
        self.assertNotIn("25", str(distribution.to_dict()))


if __name__ == "__main__":
    unittest.main()
