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
        "Technology Intelligence",
        "Technology distributions, dimensions, and classification sensitivity.",
    )
    data = load_dashboard_data()
    filters = get_filters()
    technology = apply_filters(data["technology_distribution"], filters)
    sensitivity = apply_filters(data["sensitivity"], filters)

    if render_empty_state(technology):
        return

    st.subheader("Technology label distribution")
    st.dataframe(
        technology,
        width="stretch",
        hide_index=True,
    )

    st.subheader("Explicit versus contextual sensitivity")
    if not render_empty_state(sensitivity):
        st.dataframe(
            sensitivity,
            width="stretch",
            hide_index=True,
        )

    st.caption(
        "Assignment basis describes classification methodology; it does not "
        "establish source verification or classification correctness."
    )


render()
