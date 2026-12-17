import unittest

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
from quantum_industry_intelligence.analytics.organization_technology import (
    build_organization_technology_associations,
)
from quantum_industry_intelligence.analytics.coverage_pipeline import (
    load_coverage_inputs,
)


class CoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.inputs = load_coverage_inputs()
        cls.organization_technology = (
            build_organization_technology_associations(
                cls.inputs["organization_links"],
                cls.inputs["technology_links"],
                cls.inputs["news_records"],
                cls.inputs["organizations"],
                cls.inputs["technology_taxonomy"],
            )
        )

    def test_industry_category_distribution_reconciles(self) -> None:
        distribution = build_industry_category_distribution(
            self.inputs["news_records"],
            self.inputs["categories"],
        )

        self.assertEqual(
            distribution["Record_Count"].sum(),
            len(self.inputs["news_records"]),
        )

    def test_organization_activity_covers_all_entities(self) -> None:
        activity = build_organization_activity(
            self.inputs["organization_links"],
            self.inputs["organizations"],
            self.organization_technology,
        )

        self.assertEqual(
            len(activity),
            self.inputs["organizations"]["Organisation ID"].nunique(),
        )
        self.assertEqual(
            activity["Associated_Records"].sum(),
            len(self.inputs["organization_links"]),
        )
        self.assertEqual(
            activity["Technology_Associations"].sum(),
            len(self.organization_technology),
        )

    def test_technology_distribution_reconciles(self) -> None:
        distribution = build_technology_distribution(
            self.inputs["technology_links"],
            self.inputs["technology_taxonomy"],
        )

        self.assertEqual(
            distribution["Associated_Records"].sum(),
            len(self.inputs["technology_links"]),
        )

    def test_category_technology_distribution_reconciles(self) -> None:
        distribution = build_category_technology_distribution(
            self.organization_technology
        )

        self.assertEqual(
            distribution["Associations"].sum(),
            len(self.organization_technology),
        )

    def test_geographical_and_temporal_outputs_reconcile(self) -> None:
        geography = build_geographical_distribution(
            self.inputs["news_records"]
        )
        announcement, publication = build_temporal_distribution(
            self.inputs["news_records"]
        )

        self.assertEqual(
            geography["Record_Count"].sum(),
            len(self.inputs["news_records"]),
        )
        self.assertEqual(
            announcement["Record_Count"].sum(),
            len(self.inputs["news_records"]),
        )
        self.assertEqual(
            publication["Record_Count"].sum(),
            len(self.inputs["news_records"]),
        )

    def test_funding_output_reports_records_without_amount_analysis(
        self,
    ) -> None:
        funding_records, summary, funding_organizations = (
            build_funding_intelligence(
            self.inputs["news_records"],
            self.inputs["organization_links"],
            self.inputs["organizations"],
            )
        )

        self.assertEqual(
            funding_records["Record ID"].nunique(),
            int(
                (
                    self.inputs["news_records"]["Primary Category"]
                    == "Funding & Investment"
                ).sum()
            ),
        )
        self.assertFalse(summary["Amount_Analysis_Available"].all())
        self.assertEqual(summary["Structured_Funding_Amounts"].sum(), 0)
        self.assertEqual(
            funding_organizations["Funding_Records"].sum(),
            int(
                self.inputs["organization_links"]["Record ID"].isin(
                    funding_records["Record ID"]
                ).sum()
            ),
        )

    def test_evidence_sensitivity_reconciles(self) -> None:
        distribution = build_evidence_and_sensitivity(
            self.inputs["news_records"],
            self.inputs["technology_links"],
        )

        self.assertEqual(
            distribution["Assignments"].sum(),
            len(self.inputs["technology_links"]),
        )

    def test_coverage_report_documents_unsupported_analysis(self) -> None:
        report = build_coverage_report(
            self.inputs["news_records"],
            self.inputs["verification_records"],
            self.inputs["technology_links"],
            self.inputs["organization_links"],
            self.organization_technology,
        )

        self.assertFalse(
            report["coverage"]["funding_intelligence"][
                "structured_amounts"
            ]
        )
        limitations = " ".join(report["limitations"])
        self.assertIn("Development Status", limitations)
        self.assertIn("Funding amounts", limitations)
        self.assertIn("not comprehensive", limitations)


if __name__ == "__main__":
    unittest.main()
