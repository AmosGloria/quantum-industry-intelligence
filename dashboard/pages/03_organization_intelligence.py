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
        "Organization Intelligence",
        "Organization activity, technology profiles, and partnership associations.",
    )
    data = load_dashboard_data()
    filters = get_filters()
    activity = apply_filters(data["organization_activity"], filters)
    profiles = apply_filters(data["profiles"], filters)
    partnerships = apply_filters(data["partnerships"], filters)

    if render_empty_state(profiles):
        return

    st.subheader("Organization activity")
    st.dataframe(
        activity,
        width="stretch",
        hide_index=True,
    )

    st.subheader("Organization technology profiles")
    st.dataframe(
        profiles,
        width="stretch",
        hide_index=True,
    )

    st.subheader("Partnership-technology associations")
    if not render_empty_state(partnerships):
        st.dataframe(
            partnerships,
            width="stretch",
            hide_index=True,
        )

    st.caption(
        "Partnership-level associations represent co-occurrence in a "
        "partnership record, not direct capability attribution."
    )


render()
