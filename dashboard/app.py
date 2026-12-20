import sys
from pathlib import Path

import streamlit as st

FAVICON_PATH = Path(__file__).resolve().parent / "assets" / "favicon.ico"
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.components.layout import render_sidebar_filters
from dashboard.services.data_service import (
    load_dashboard_data,
    load_dashboard_metadata,
)


st.set_page_config(
    page_title="Quantum Industry Intelligence",
    page_icon=str(FAVICON_PATH),
    layout="wide",
)


def load_data():
    try:
        metadata = load_dashboard_metadata()
        data = load_dashboard_data()
    except (FileNotFoundError, ValueError) as error:
        st.error(str(error))
        st.info("Run `qii-pipeline` to regenerate dashboard data.")
        st.stop()

    return metadata, data


metadata, data = load_data()
render_sidebar_filters(data)

overview = st.Page(
    "pages/01_executive_overview.py",
    title="Executive Intelligence Overview",
    icon=":material/dashboard:",
    default=True,
)
industry = st.Page(
    "pages/02_industry_activity.py",
    title="Industry Activity",
    icon=":material/insights:",
)
organizations = st.Page(
    "pages/03_organization_intelligence.py",
    title="Organization Intelligence",
    icon=":material/corporate_fare:",
)
technology = st.Page(
    "pages/04_technology_intelligence.py",
    title="Technology Intelligence",
    icon=":material/precision_manufacturing:",
)
geography = st.Page(
    "pages/05_geographical_intelligence.py",
    title="Geographical Intelligence",
    icon=":material/public:",
)
funding = st.Page(
    "pages/06_funding_investment.py",
    title="Funding and Investment",
    icon=":material/payments:",
)
temporal = st.Page(
    "pages/07_temporal_intelligence.py",
    title="Temporal Intelligence",
    icon=":material/timeline:",
)
explorer = st.Page(
    "pages/08_data_explorer.py",
    title="Data Explorer",
    icon=":material/table_view:",
)
methodology = st.Page(
    "pages/09_methodology_quality.py",
    title="Methodology and Data Quality",
    icon=":material/verified:",
)

navigation = st.navigation(
    [
        overview,
        industry,
        organizations,
        technology,
        geography,
        funding,
        temporal,
        explorer,
        methodology,
    ],
    position="sidebar",
)
navigation.run()
