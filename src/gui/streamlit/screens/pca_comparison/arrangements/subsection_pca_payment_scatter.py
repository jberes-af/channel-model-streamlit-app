# src/gui/streamlit/screens/pca_model/arrangements/subsection_pca_payment_scatter.py

import streamlit as st

from src.application.use_cases.pca.pca_payment_arrangement_dtos import (
    PcaPaymentArrangementResult,
)
from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioComparisonRequest,
)
from src.infrastructure.visualization.plotly.pca_payment_arrangement_scatter_renderer import (
    PcaPaymentArrangementScatterRenderer,
)
from src.interface_adapters.presenters.pca_payment_arrangement_scatter_presenter import (
    MARKER_SYMBOLS,
    X_AXIS_CHOICES,
    X_PATIENT_MINUTES,
    PcaPaymentArrangementScatterPresenter,
)

GROUP_SELECTION_KEY = "pca_payment_scatter_selected_payment_groups"
X_AXIS_KEY = "pca_payment_scatter_x_axis"
BENCHMARKS_KEY = "pca_payment_scatter_show_benchmarks"
SHAPE_MAP_KEY = "pca_payment_scatter_shape_map"
MAX_SELECTED_GROUPS = 6


def render_pca_payment_arrangement_scatter(
    candidate_arrangements: tuple[PcaPaymentArrangementResult, ...],
    benchmark_arrangements: tuple[PcaPaymentArrangementResult, ...],
    submitted_request: PcaScenarioComparisonRequest,
) -> None:
    presenter = PcaPaymentArrangementScatterPresenter()
    available_groups = presenter.available_groups(candidate_arrangements)
    if not available_groups:
        st.info("No payment groups are available for the scatter chart.")
        return

    options = tuple(group.group_id for group in available_groups)
    labels = {group.group_id: group.label for group in available_groups}
    old_value = st.session_state.get(GROUP_SELECTION_KEY)
    if GROUP_SELECTION_KEY not in st.session_state:
        selected = (options[0],)
        removed: tuple[str, ...] = ()
    elif isinstance(old_value, (list, tuple)):
        selected = tuple(dict.fromkeys(
            value for value in old_value if value in options
        ))[:MAX_SELECTED_GROUPS]
        removed = tuple(value for value in old_value if value not in options)
        if old_value and not selected:
            selected = (options[0],)
    else:
        selected = (options[0],)
        removed = ()
    st.session_state[GROUP_SELECTION_KEY] = list(selected)
    if removed:
        st.info(
            "Unavailable payment-group selections were cleared because they are "
            "not present under the current published-result filters."
        )

    # col_groups, col_axis, col_benchmarks = st.columns(
    #    [2.2, 2, 1.3], gap="small"
    # )
    # with col_groups:
    selected_group_ids = st.multiselect(
        "Payment arrangements (up to six)",
        options=options,
        key=GROUP_SELECTION_KEY,
        format_func=lambda group_id: labels[group_id],
        max_selections=MAX_SELECTED_GROUPS,
        help=(
            "Each selected payment group can contain multiple workload modes. "
            "The first available group is selected initially."
        ),
    )

    prior_shape_map = st.session_state.get(SHAPE_MAP_KEY, {})
    if not isinstance(prior_shape_map, dict):
        prior_shape_map = {}
    shape_map: dict[str, str] = {}
    for group_id in selected_group_ids:
        symbol = prior_shape_map.get(group_id)
        if symbol in MARKER_SYMBOLS and symbol not in shape_map.values():
            shape_map[group_id] = symbol
    for group_id in selected_group_ids:
        if group_id in shape_map:
            continue
        unused_symbols = tuple(
            symbol for symbol in MARKER_SYMBOLS
            if symbol not in shape_map.values()
        )
        if unused_symbols:
            shape_map[group_id] = unused_symbols[0]
    st.session_state[SHAPE_MAP_KEY] = shape_map

    # with col_axis:
    if st.session_state.get(X_AXIS_KEY) not in X_AXIS_CHOICES:
        st.session_state[X_AXIS_KEY] = X_PATIENT_MINUTES
    x_axis_choice = st.selectbox(
        "X-axis",
        options=X_AXIS_CHOICES,
        key=X_AXIS_KEY,
    )

    # with col_benchmarks:
    if BENCHMARKS_KEY not in st.session_state:
        st.session_state[BENCHMARKS_KEY] = False
    show_benchmarks = st.checkbox(
        "Show paired $50 benchmarks",
        key=BENCHMARKS_KEY,
        help=(
            "Benchmarks retain the paired workload and practitioner shares, "
            "with CCC percentage shares set to zero."
        ),
    )

    if x_axis_choice == X_AXIS_CHOICES[2]:
        st.caption(
            "Product of means: mean patient-session minutes per patient-month × "
            "mean total patient-session minutes per PCA-month (minutes²). "
            "This is not a mean of trial-level products."
        )

    view_model = presenter.present(
        candidate_arrangements=candidate_arrangements,
        benchmark_arrangements=benchmark_arrangements,
        selected_group_ids=tuple(selected_group_ids),
        marker_symbols=shape_map,
        x_axis_choice=x_axis_choice,
        include_benchmarks=show_benchmarks,
        submitted_request=submitted_request,
    )
    st.caption(
        f"{view_model.available_group_count} payment group(s) available; "
        f"{view_model.plotted_point_count} recipient point(s) plotted. "
        + (
            f"{view_model.omitted_point_count} point(s) omitted because required "
            "values are unavailable."
            if view_model.omitted_point_count
            else ""
        )
    )
    if not view_model.points:
        st.info("No selected payment arrangements have complete chart values.")
        return
    st.plotly_chart(
        PcaPaymentArrangementScatterRenderer().render(view_model),
        key="pca_payment_arrangements_receipts_scatter",
        width="stretch",
        config={"displayModeBar": False},
    )
