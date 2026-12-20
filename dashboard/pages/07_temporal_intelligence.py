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
    load_dashboard_data,
)


def render() -> None:
    render_page_header(
        "Temporal Intelligence",
        "Announcement and publication activity by month.",
    )
    data = load_dashboard_data()
    filters = get_filters()
    announcement = apply_filters(
        data["announcement_temporal"],
        filters,
    )
    publication = apply_filters(
        data["publication_temporal"],
        filters,
    )

    st.subheader("Announcement month")
    if not render_empty_state(announcement):
        st.bar_chart(
            announcement.groupby("Month", as_index=False)
            .agg(Records=("Record_Count", "sum"))
            .set_index("Month")
        )

    st.subheader("Publication month")
    if not render_empty_state(publication):
        st.bar_chart(
            publication.groupby("Month", as_index=False)
            .agg(Records=("Record_Count", "sum"))
            .set_index("Month")
        )


render()
