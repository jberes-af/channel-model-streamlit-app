# src/gui/streamlit/screens/pca/subsection_inputs_revenue_shares.py

from decimal import Decimal

import streamlit as st

from src.gui.streamlit.screens.pca.pca_shared import (
    PCA_INPUTS_TEXT_NOTES_LOOKUP,
)
from src.gui.streamlit.screens.pca.utils_pca_format import (
    _format_expander_pca_revenue_sharing
)
from src.infrastructure.visualization.plotly.collection_share_donut_renderer import (
    PlotlyCollectionShareDonutRenderer,
)
from src.interface_adapters.view_models.common.charts_view_model import (
    CollectionShareDonutViewModel,
)

PRACTITIONER_SHARE_KEY = "pca_practitioner_share_pct"
CCC_SHARE_KEY = "pca_ccc_share_pct"
PRACTITIONER_LOCK_KEY = "pca_practitioner_share_locked"
CCC_LOCK_KEY = "pca_ccc_share_locked"
SHARE_DONUT_CHART_KEY = "pca_rtm_collections_share_donut"


def _whole_percentage(value: object, default: int) -> int:
    try:
        parsed = Decimal(str(value))
    except (ValueError, TypeError, ArithmeticError):
        return default
    if not parsed.is_finite() or parsed != parsed.to_integral_value():
        return default
    return min(100, max(0, int(parsed)))


def _initialize_allocation_state() -> None:
    """Initialize missing state and repair invalid state before widget creation.

    Non-finite or non-integral values reset to the existing defaults; integral
    values are clamped to 0–100. If the total is overallocated, a sole locked
    share is preserved; otherwise Practitioner is preserved and CCC is capped
    at the remainder.
    """
    state = st.session_state
    state.setdefault(PRACTITIONER_SHARE_KEY, 50)
    state.setdefault(CCC_SHARE_KEY, 25)
    state.setdefault(PRACTITIONER_LOCK_KEY, False)
    state.setdefault(CCC_LOCK_KEY, False)

    if not isinstance(state[PRACTITIONER_LOCK_KEY], bool):
        state[PRACTITIONER_LOCK_KEY] = False
    if not isinstance(state[CCC_LOCK_KEY], bool):
        state[CCC_LOCK_KEY] = False

    practitioner = _whole_percentage(state[PRACTITIONER_SHARE_KEY], 50)
    ccc = _whole_percentage(state[CCC_SHARE_KEY], 25)
    if practitioner + ccc > 100:
        practitioner_locked = state[PRACTITIONER_LOCK_KEY]
        ccc_locked = state[CCC_LOCK_KEY]
        if practitioner_locked and not ccc_locked:
            ccc = 100 - practitioner
        elif ccc_locked and not practitioner_locked:
            practitioner = 100 - ccc
        else:
            # Invalid legacy state is recovered deterministically: retain
            # Practitioner first, then cap CCC at the remaining percentage.
            ccc = 100 - practitioner

    if type(state[PRACTITIONER_SHARE_KEY]) is not int or state[
        PRACTITIONER_SHARE_KEY
    ] != practitioner:
        state[PRACTITIONER_SHARE_KEY] = practitioner
    if type(state[CCC_SHARE_KEY]) is not int or state[CCC_SHARE_KEY] != ccc:
        state[CCC_SHARE_KEY] = ccc


def _reconcile_practitioner_change() -> None:
    state = st.session_state
    practitioner = int(state[PRACTITIONER_SHARE_KEY])
    ccc = int(state[CCC_SHARE_KEY])
    if practitioner + ccc > 100:
        if state[CCC_LOCK_KEY]:
            practitioner = 100 - ccc
        else:
            ccc = 100 - practitioner
    state[PRACTITIONER_SHARE_KEY] = practitioner
    state[CCC_SHARE_KEY] = ccc


def _reconcile_ccc_change() -> None:
    state = st.session_state
    practitioner = int(state[PRACTITIONER_SHARE_KEY])
    ccc = int(state[CCC_SHARE_KEY])
    if practitioner + ccc > 100:
        if state[PRACTITIONER_LOCK_KEY]:
            ccc = 100 - practitioner
        else:
            practitioner = 100 - ccc
    state[PRACTITIONER_SHARE_KEY] = practitioner
    state[CCC_SHARE_KEY] = ccc


def render_rtm_revenue_percent_allocations() -> tuple[Decimal, Decimal, Decimal]:
    _format_expander_pca_revenue_sharing()
    _initialize_allocation_state()

    with st.expander(
            "03: RTM Collections Allocation",
            expanded=False,
            key="rtm_allocation_expander",
    ):
        allocation_col, chart_col = st.columns([1.15, 0.85], gap="small")

        with allocation_col:
            practitioner_slider_col, practitioner_lock_col = st.columns(
                [3, 1.5], gap="small"
            )
            with practitioner_slider_col:
                st.slider(
                    "Practitioner Share (%)",
                    min_value=0,
                    max_value=100,
                    key=PRACTITIONER_SHARE_KEY,
                    disabled=st.session_state[PRACTITIONER_LOCK_KEY],
                    on_change=_reconcile_practitioner_change,
                    help=PCA_INPUTS_TEXT_NOTES_LOOKUP["help_practitioner_rev_share"],
                )
            with practitioner_lock_col:
                st.checkbox(
                    "Lock practitioner share",
                    key=PRACTITIONER_LOCK_KEY,
                    help="Keep this allocation fixed while adjusting the other share.",
                )

            ccc_slider_col, ccc_lock_col = st.columns([3, 1.5], gap="small")
            with ccc_slider_col:
                st.slider(
                    "CCC Share (%)",
                    min_value=0,
                    max_value=100,
                    key=CCC_SHARE_KEY,
                    disabled=st.session_state[CCC_LOCK_KEY],
                    on_change=_reconcile_ccc_change,
                    help=PCA_INPUTS_TEXT_NOTES_LOOKUP["help_ccc_rev_share"],
                )
            with ccc_lock_col:
                st.checkbox(
                    "Lock CCC share",
                    key=CCC_LOCK_KEY,
                    help="Keep this allocation fixed while adjusting the other share.",
                )

            practitioner_percent = int(st.session_state[PRACTITIONER_SHARE_KEY])
            ccc_percent = int(st.session_state[CCC_SHARE_KEY])
            alerta_percent = 100 - practitioner_percent - ccc_percent
            st.metric(
                "Alerta Family Share (%)",
                f"{alerta_percent}%",
            )

        with chart_col:
            figure = PlotlyCollectionShareDonutRenderer().render(
                CollectionShareDonutViewModel(
                    practitioner_percent=practitioner_percent,
                    ccc_percent=ccc_percent,
                    alerta_family_percent=alerta_percent,
                )
            )
            st.plotly_chart(
                figure,
                width="stretch",
                key=SHARE_DONUT_CHART_KEY,
                config={"displayModeBar": False},
            )

        return (
            Decimal(practitioner_percent) / Decimal(100),
            Decimal(ccc_percent) / Decimal(100),
            Decimal(alerta_percent) / Decimal(100),
        )
