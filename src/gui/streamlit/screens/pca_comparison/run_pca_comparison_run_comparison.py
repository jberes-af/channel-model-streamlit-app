# src/gui/streamlit/screens/pca_model/pca_comparison/run_pca_comparison_run_comparison.py

from io import StringIO

import csv
import pandas as pd
import streamlit as st

from src.application.use_cases.pca.pca_scenario_comparison_dtos import (
    PcaScenarioComparisonRequest
)
from src.gui.streamlit.screens.pca_comparison.results_dashboard_pca_comparison import (
    render_pca_scenario_dashboard
)
from src.gui.streamlit.screens.pca_comparison.input_section_parameters_pca_comparison import (
    RESULT_KEY,
    REQUEST_KEY,
    SUBMITTED_BASE_REVISION_KEY,
    SUBMITTED_BASE_SOURCE_KEY,
    _scenario_record
)
from src.gui.streamlit.screens.pca_shared.pca_state_keys import (
    PCA_COMPARE_SCENARIOS_BUTTON_KEY,
)
from src.interface_adapters.view_models.pca_scenario_comparison_view_model import (
    PcaScenarioComparisonViewModel
)
from src.gui.streamlit.screens.pca_shared.utils_pca_format import (
    format_button_compare_scenarios,
    _format_expander_pca_comparison_funding_ranking,
)


def render_run_comparison_button(
        comparison_request: PcaScenarioComparisonRequest | None,
        error,
        scenario_count,
        controller,
        base_revision: int,
        base_source: str | None = None,
):
    st.write("")

    format_button_compare_scenarios()

    clicked = st.button(
        "Run Scenario Comparison",
        type="primary",
        disabled=(comparison_request is None
                  or bool(error) or scenario_count == 0
                  ),
        key=PCA_COMPARE_SCENARIOS_BUTTON_KEY,
    )

    st.write("")

    if clicked and comparison_request is not None:
        try:
            result = controller.compare(comparison_request)
        except (ValueError, ArithmeticError) as exc:
            st.error(str(exc))
        else:
            st.session_state[REQUEST_KEY] = comparison_request
            st.session_state[RESULT_KEY] = result
            st.session_state[SUBMITTED_BASE_REVISION_KEY] = base_revision
            st.session_state[SUBMITTED_BASE_SOURCE_KEY] = (
                base_source or "Source label unavailable for this saved run"
            )


def _render_funding_rank_section(
        response
):
    _format_expander_pca_comparison_funding_ranking()
    with st.expander(
            label="**Funding Ranking**",
            expanded=False,
            key="pca_model-compare-funding-ranking-expander",
    ):
        # st.markdown("**Funding ranking**")
        st.caption(
            f"Seed {response.random_seed}; {response.trials_per_scenario} "
            f"trials per scenario. "
            f"Fee: ${response.fee_per_patient_month:,.2f} per admitted "
            f"patient-month. "
            "Coverage is the share of valid, positive-patient trials "
            "where assigned CCC "
            "management plus device receipts meet the fee."
        )
        st.caption(
            "A higher CCC allocation can improve fee coverage without "
            "increasing total "
            "collections. Total modeled collections and Alerta Family "
            "receipts are shown below."
        )

        records = [_scenario_record(item) for item in response.scenarios]
        st.dataframe(
            pd.DataFrame(records),
            hide_index=True,
            width="stretch",
        )
        csv_buffer = StringIO()

        if records:
            writer = csv.DictWriter(csv_buffer, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)

        st.download_button(
            "Download scenario pca_comparison CSV",
            data=csv_buffer.getvalue(),
            file_name="pca_scenario_comparison.csv",
            mime="text/csv",
            key="pca_scenario_comparison_csv",
            disabled=not records,
        )


def render_saved_result(
        current_request: PcaScenarioComparisonRequest | None,
        current_base_revision: int,
) -> None:
    saved: PcaScenarioComparisonViewModel | None = (
        st.session_state.get(RESULT_KEY)
    )
    if saved is None:
        return

    saved_request = st.session_state.get(REQUEST_KEY)

    st.markdown("### Outputs")
    if (
            saved_request != current_request
            or (st.session_state.get(SUBMITTED_BASE_REVISION_KEY)
                != current_base_revision)
    ):
        st.warning("Scenario pca_comparison is stale. Run it again to use "
                   "current assumptions.")

    # --- COMPARISON RESULTS SECTION

    if saved_request is not None:
        render_pca_scenario_dashboard(saved, saved_request)
    response = saved.response

    # --- FUNDING RANK SECTION

    _render_funding_rank_section(response)
