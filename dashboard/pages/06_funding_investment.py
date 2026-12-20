import sys
from pathlib import Path

import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from dashboard.components.layout import (
    get_filters,
    render_empty_state,
    render_page_header,
)
from dashboard.services.data_service import (
    apply_filters,
    filter_news_records,
    load_dashboard_data,
)


def render() -> None:
    render_page_header(
        "Funding and Investment",
        "Funding announcements and organization participation.",
    )
    data = load_dashboard_data()
    filters = get_filters()
    funding, _ = filter_news_records(
        data["news"],
        data["associations"],
        filters,
    )
    funding = funding[
        funding["Primary Category"] == "Funding & Investment"
    ]
    organizations = apply_filters(
        data["funding_organizations"],
        filters,
    )

    if render_empty_state(funding):
        return

    st.dataframe(
        funding[
            [
                "Record ID",
                "Company",
                "Headline",
                "Announcement Date",
                "Publication Date",
                "Country",
                "Primary Source URL",
                "Supporting Source URL",
            ]
        ],
        width="stretch",
        hide_index=True,
    )

    st.subheader("Organization participation")
    if not organizations.empty:
        st.dataframe(
            organizations,
            width="stretch",
            hide_index=True,
        )

    st.warning(
        "Structured funding amounts are unavailable. Amount, currency, "
        "disbursement, and concentration analysis is not reported."
    )


render()
