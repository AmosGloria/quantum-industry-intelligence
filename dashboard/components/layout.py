from __future__ import annotations

import pandas as pd
import streamlit as st

from dashboard.services.data_service import (
    DashboardFilters,
    get_filter_options,
)


def render_page_header(title: str, description: str) -> None:
    st.title(title)
    st.caption(description)


def render_kpis(metrics: dict[str, int]) -> None:
    columns = st.columns(len(metrics))

    for column, (label, value) in zip(columns, metrics.items()):
        column.metric(label, f"{value:,}")


def render_empty_state(frame: pd.DataFrame) -> bool:
    if frame.empty:
        st.info("No records match the selected filters.")
        return True

    return False


def render_sidebar_filters(
    data: dict[str, pd.DataFrame],
) -> DashboardFilters:
    options = get_filter_options(data)

    def selection(label: str, values: list[str]) -> str | None:
        choice = st.sidebar.selectbox(
            label,
            ["All"] + values,
            key=f"dashboard_{label.lower().replace(' ', '_')}",
        )
        return None if choice == "All" else choice

    st.sidebar.header("Global filters")
    filters = DashboardFilters(
        category=selection("Industry category", options["categories"]),
        country=selection("Country", options["countries"]),
        organization=selection(
            "Organization",
            options["organizations"],
        ),
        technology=selection("Technology", options["technologies"]),
        dimension=selection("Dimension", options["dimensions"]),
        attribution_type=selection(
            "Attribution type",
            options["attribution_types"],
        ),
    )
    st.session_state.dashboard_filters = filters
    return filters


def get_filters() -> DashboardFilters:
    return st.session_state.get(
        "dashboard_filters",
        DashboardFilters(),
    )


def render_source_link(
    label: str,
    url: str | None,
) -> None:
    if (
        isinstance(url, str)
        and url.strip().startswith(("http://", "https://"))
    ):
        st.markdown(f"[{label}]({url})")
    else:
        st.caption(
            f"{label} URL unavailable; source label: "
            f"{url if isinstance(url, str) and url.strip() else 'not provided'}"
        )
