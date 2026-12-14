# src/gui/streamlit/screens/pca_model/pca_shared/utils_pca_format.py

import streamlit as st

from src.gui.streamlit.screens.pca_shared.pca_state_keys import (
    PCA_SERVICE_FEE_ASSESS_BUTTON_KEY,
    PCA_DEVICE_SERVICE_SCENARIO_EXPANDER,
    PCA_COMPARE_SCENARIOS_BUTTON_KEY,
    PCA_COMPARE_VALIDATION_CHECK_EXPANDER_KEY,
    PCA_COMPARE_SCENARIOS_USE_LAST_BUTTON_KEY,
    PCA_COMPARE_USE_CONFIGURED_BUTTON_KEY,
    PCA_MODEL_SPLITS_P_PM_EXPANDER_KEY,
)


DARK_ORANGE: str = "#D4861E"
WHITE: str = "#FFFFFF"
PEACH_LIGHT: str = "#FFF1E8"
PEACH_DARK: str = "#F0D3BF"
GRAY_LIGHT: str = "#F2F4F7"
GRAY_DARK: str = "#D8DEE6"
GRAY_CHARCOAL: str = "#4b4b4b"

BUTTON_FONT_SIZE = 1.20


# --- BUTTONS

def format_button_pca_run_model():
    st.html(
        """
        <style>
        .st-key-pca_run_model button p {
            font-size: 1.25rem;
            font-weight: 600;
        }
        </style>
        """
    )


def format_button_pca_assess_fee() -> None:
    st.html(
        f"""
        <style>
        .st-key-{PCA_SERVICE_FEE_ASSESS_BUTTON_KEY} button {{
            background-color: {DARK_ORANGE};
            color: {WHITE};
            border-color: {DARK_ORANGE};
        }}

        .st-key-{PCA_SERVICE_FEE_ASSESS_BUTTON_KEY} button p {{
            font-size: {BUTTON_FONT_SIZE}rem;
            font-weight: 600;
            color: {WHITE};
        }}
        </style>
        """
    )


def format_button_compare_scenarios() -> None:
    st.html(
        f"""
        <style>
        .st-key-{PCA_COMPARE_SCENARIOS_BUTTON_KEY} button p {{
            font-size: {BUTTON_FONT_SIZE}rem;
            font-weight: 600;
        }}
        </style>
        """
    )


def format_button_use_last_pca_model_assumptions() -> None:
    st.html(
        f"""
        <style>
        .st-key-{PCA_COMPARE_SCENARIOS_USE_LAST_BUTTON_KEY} button {{
            background-color: {PEACH_LIGHT};
            color: {PEACH_DARK};
            border-color: {PEACH_DARK};
        }}

        .st-key-{PCA_COMPARE_SCENARIOS_USE_LAST_BUTTON_KEY} button p {{
            font-size: {BUTTON_FONT_SIZE}rem;
            font-weight: 600;
            color: {GRAY_CHARCOAL};
        }}
        </style>
        """
    )


def format_button_use_configured_pca_defaults() -> None:
    st.html(
        f"""
        <style>
        .st-key-{PCA_COMPARE_USE_CONFIGURED_BUTTON_KEY} button {{
            background-color: {GRAY_LIGHT};
            color: {GRAY_CHARCOAL};
            border-color: {GRAY_DARK};
        }}

        .st-key-{PCA_COMPARE_USE_CONFIGURED_BUTTON_KEY} button p {{
            font-size: 1.25rem;
            font-weight: 600;
            color: {GRAY_CHARCOAL};
        }}
        </style>
        """
    )


# --- METRIC CARD

def format_metric_card_white() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-white-metrics [data-testid="stMetric"] {
            background-color: #FFFFFF;
        }
        </style>
        """
    )


def format_metric_card_peach() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-peach-metrics [data-testid="stMetric"] {
            background-color: #FFF1E8;
            border: 1px solid #F0D3BF;
        }
        </style>
        """
    )


def format_metric_card_peach2() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-peach-metrics-pca_model-performance [data-testid="stMetric"] {
            background-color: #FFF1E8;
            border: 1px solid #F0D3BF;
        }
        </style>
        """
    )


def format_metric_card_peach3() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-peach-metrics-pca_model-sessions-per-patient [data-testid="stMetric"] {
            background-color: #FFF1E8;
            border: 1px solid #F0D3BF;
        }
        </style>
        """
    )


def format_metric_card_lavender() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-lavender-metrics [data-testid="stMetric"] {
            background-color: #F2EEFA;
        }
        </style>
        """
    )


def format_metric_card_gray() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-gray-metrics [data-testid="stMetric"] {
            background-color: #F2F4F7;
        }
        </style>
        """
    )


def format_metric_card_pink() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-pink-metrics [data-testid="stMetric"] {
            background-color: #FCEEF1;
        }
        </style>
        """
    )


def format_metric_card_green() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-green-metrics [data-testid="stMetric"] {
            background-color: #EAF6EE;
        }
        </style>
        """
    )


def format_metric_card_green_pca_wages_fee() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-green-metrics_pca_wages_fee [data-testid="stMetric"] {
            background-color: #EAF6EE;
        }
        </style>
        """
    )


def format_metric_card_pink_pca_wages_fee() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-pink-metrics_pca_wages_fee [data-testid="stMetric"] {
            background-color: #FCEEF1;
        }
        </style>
        """
    )


def format_metric_card_white_pca_wages_fee() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-white-metrics_pca_wages_fee [data-testid="stMetric"] {
            background-color: #FFFFFF;
        }
        </style>
        """
    )


def format_metric_card_peach_pca_wages_fee() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-peach-metrics_pca_wages_fee [data-testid="stMetric"] {
            background-color: #FFF1E8;
            border: 1px solid #F0D3BF;
        }
        </style>
        """
    )


def format_metric_card_pink_pca_wages_fee2() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-pink-metrics-pca_model-wages-fee [data-testid="stMetric"] {
            background-color: #FCEEF1;
            border: 1px solid #EBCBD2;
        }
        </style>
        """
    )


def format_metric_card_green_pca_wages_fee2() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-green-metrics-pca_model-wages-fee [data-testid="stMetric"] {
            background-color: #EAF6EE;
            border: 1px solid #C8E6D0;
        }
        </style>
        """
    )


def format_metric_card_pink_compare_gap() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-pink-metrics-compare-median-gap [data-testid="stMetric"] {
            background-color: #FCEEF1;
        }
        </style>
        """
    )


def format_metric_card_green_compare_gap() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-green-metrics-compare-median-gap-surplus [data-testid="stMetric"] {
            background-color: #EAF6EE;
        }
        </style>
        """
    )


def format_metric_card_pink_compare_validation_net_af() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-pink-metrics-compare-validation-net-af [data-testid="stMetric"] {
            background-color: #FCEEF1;
        }
        </style>
        """
    )


def format_metric_card_pink_compare_validation_fee_v_receipts() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-pink-metrics-compare-validation-fee-v-receipts [data-testid="stMetric"] {
            background-color: #FCEEF1;
        }
        </style>
        """
    )


def format_metric_card_green_compare_validation_fee_v_receipts() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-green-metrics-compare-validation-fee-v-receipts [data-testid="stMetric"] {
            background-color: #EAF6EE;
        }
        </style>
        """
    )


def format_metric_card_pink_collections_per_unit() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-pink-metrics-collections_per_unit [data-testid="stMetric"] {
            background-color: #FCEEF1;
        }
        </style>
        """
    )


def format_metric_card_green_collections_per_unit() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-green-metrics-collections_per_unit [data-testid="stMetric"] {
            background-color: #EAF6EE;
        }
        </style>
        """
    )


# --- EXPANDERS

def format_expander_pca_availability() -> None:
    st.html(
        """
        <style>
        .st-key-pca_time_availability_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-pca_time_availability_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def format_expander_pca_distribution() -> None:
    st.html(
        """
        <style>
        .st-key-pca_time_distribution_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-pca_time_distribution_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def format_expander_pca_revenue_sharing() -> None:
    st.html(
        """
        <style>
        .st-key-rtm_allocation_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-rtm_allocation_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def format_expander_pca_rtm_reimbursement() -> None:
    st.html(
        """
        <style>
        .st-key-rtm_reimbursement_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-rtm_reimbursement_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def format_expander_pca_simulation() -> None:
    st.html(
        """
        <style>
        .st-key-simulation_inputs_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-simulation_inputs_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def format_expander_pca_results_rtm_activity() -> None:
    st.html(
        """
        <style>
        .st-key-pca_results_patient_rtm_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-pca_results_patient_rtm_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def format_expander_pca_results_pca_workload() -> None:
    st.html(
        """
        <style>
        .st-key-pca_results_pca_performance_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-pca_results_pca_performance_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def format_expander_pca_results_pca_workload2() -> None:
    st.html(
        """
        <style>
        .st-key-pca_results_workload-details_expander details {
            border: none;
        }
        .st-key-pca_results_workload-details_expander details summary p {
            font-size: 1.1rem;
            font-weight: 500;
        }
        </style>
        """
    )


def format_expander_pca_results_collections_share() -> None:
    st.html(
        """
        <style>
        .st-key-pca_results_collections_sharing_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-pca_results_collections_sharing_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def format_expander_pca_results_ccc_fee() -> None:
    st.html(
        """
        <style>
        .st-key-pca_results_ccc_fee_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-pca_results_ccc_fee_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def format_expander_pca_wage_fee_section() -> None:
    st.html(
        """
        <style>
        .st-key-pca_wage_fee_section_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-pca_wage_fee_section_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def format_expander_pca_ccc_fee_funding() -> None:
    st.html(
        """
        <style>
        .st-key-pca_ccc_fee_funding_analysis_expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-pca_ccc_fee_funding_analysis_expander details summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def format_expander_pca_device_monitoring_included() -> None:
    st.html(
        f"""
        <style>
        .st-key-{PCA_DEVICE_SERVICE_SCENARIO_EXPANDER} details {{
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
            background-color: #FFF8DB;
        }}
        .st-key-{PCA_DEVICE_SERVICE_SCENARIO_EXPANDER} details summary p {{
            font-size: 1.25rem;
            font-weight: 500;
        }}
        </style>
        """
    )


def format_expander_pca_comparison_funding_ranking() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-compare-funding-ranking-expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-pca_model-compare-funding-ranking-expander summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def format_expander_pca_comparison_ref_scatter_plots() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-compare-ref-scatter-plots-expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-pca_model-compare-ref-scatter-plots-expander summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def format_expander_pca_comparison_base_assumptions() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-compare-base-assumptions-expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-pca_model-compare-base-assumptions-expander summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def format_expander_pca_comparison_input_parameters() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-compare-input-parameters-expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-pca_model-compare-input-parameters-expander summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def format_expander_pca_comparison_validation() -> None:
    st.html(
        f"""
        <style>
        .st-key-{PCA_COMPARE_VALIDATION_CHECK_EXPANDER_KEY} details {{
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }}
        .st-key-{PCA_COMPARE_VALIDATION_CHECK_EXPANDER_KEY} summary p {{
            font-size: 1.25rem;
            font-weight: 500;
        }}
        </style>
        """
    )


def format_expander_pca_comparison_model_inputs_config() -> None:
    st.html(
        """
        <style>
        .st-key-pca_model-compare-inputs-config-expander details {
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }
        .st-key-pca_model-compare-inputs-config-expander summary p {
            font-size: 1.25rem;
            font-weight: 500;
        }
        </style>
        """
    )


def format_expander_pca_model_collections_splits_ppm() -> None:
    st.html(
        f"""
        <style>
        .st-key-{PCA_MODEL_SPLITS_P_PM_EXPANDER_KEY} details {{
            border: 1px solid #D0D5DD;
            border-radius: 0.5rem;
        }}
        .st-key-{PCA_MODEL_SPLITS_P_PM_EXPANDER_KEY} summary p {{
            font-size: 1.25rem;
            font-weight: 500;
        }}
        </style>
        """
    )
