import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest


class DashboardAppTests(unittest.TestCase):
    def test_every_dashboard_page_renders_without_errors(self) -> None:
        app_path = (
            Path(__file__).resolve().parents[1]
            / "dashboard"
            / "app.py"
        )
        pages = [
            "pages/01_executive_overview.py",
            "pages/02_industry_activity.py",
            "pages/03_organization_intelligence.py",
            "pages/04_technology_intelligence.py",
            "pages/05_geographical_intelligence.py",
            "pages/06_funding_investment.py",
            "pages/07_temporal_intelligence.py",
            "pages/08_data_explorer.py",
            "pages/09_methodology_quality.py",
        ]

        for page in pages:
            with self.subTest(page=page):
                app = AppTest.from_file(
                    str(app_path)
                ).run(timeout=60)
                app.switch_page(page).run(timeout=60)

                self.assertEqual(
                    len(app.exception),
                    0,
                    app.exception,
                )


if __name__ == "__main__":
    unittest.main()
