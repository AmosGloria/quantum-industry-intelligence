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
        "Geographical Intelligence",
        "Standardized country activity and category distribution.",
    )
    data = load_dashboard_data()
    geography = apply_filters(data["geography"], get_filters())

    if render_empty_state(geography):
        return

    st.bar_chart(
        geography.groupby(
            "Standardised Country",
            as_index=False,
        )
        .agg(Records=("Record_Count", "sum"))
        .set_index("Standardised Country")
    )

    st.subheader("Country-category detail")
    st.dataframe(
        geography,
        width="stretch",
        hide_index=True,
    )

    st.caption(
        "Country reflects the source record's stated geography, not every "
        "organization's headquarters or operating jurisdiction."
    )


render()
