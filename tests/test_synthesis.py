import unittest

from quantum_industry_intelligence.analytics.coverage import (
    build_funding_intelligence,
    build_geographical_distribution,
    build_industry_category_distribution,
    build_organization_activity,
    build_technology_distribution,
)
from quantum_industry_intelligence.analytics.coverage_pipeline import (
    load_coverage_inputs,
)
from quantum_industry_intelligence.analytics.organization_technology import (
    build_organization_technology_associations,
)
from quantum_industry_intelligence.analytics.synthesis import (
    build_intelligence_synthesis,
)


class SynthesisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.inputs = load_coverage_inputs()
        cls.associations = build_organization_technology_associations(
            cls.inputs["organization_links"],
            cls.inputs["technology_links"],
            cls.inputs["news_records"],
            cls.inputs["organizations"],
            cls.inputs["technology_taxonomy"],
        )

    def test_synthesis_is_descriptive_and_reconciled(self) -> None:
        industry = build_industry_category_distribution(
            self.inputs["news_records"],
            self.inputs["categories"],
        )
        organization = build_organization_activity(
            self.inputs["organization_links"],
            self.inputs["organizations"],
            self.associations,
        )
        technology = build_technology_distribution(
            self.inputs["technology_links"],
            self.inputs["technology_taxonomy"],
        )
        geography = build_geographical_distribution(
            self.inputs["news_records"]
        )
        _, funding_summary, _ = build_funding_intelligence(
            self.inputs["news_records"],
            self.inputs["organization_links"],
            self.inputs["organizations"],
        )

        signals, report = build_intelligence_synthesis(
            self.inputs["news_records"],
            industry,
            organization,
            technology,
            geography,
            funding_summary,
            self.associations,
            {"coverage": {}, "limitations": ["Pilot limitation"]},
        )

        self.assertGreaterEqual(len(signals), 5)
        self.assertEqual(report["record_count"], 25)
        self.assertEqual(report["signal_count"], len(signals))
        self.assertIn(
            "No direct organization attribution claim",
            " ".join(report["unsupported_claims"]),
        )
        self.assertIn(
            "funding",
            " ".join(signals["Domain"].str.casefold()),
        )


if __name__ == "__main__":
    unittest.main()
