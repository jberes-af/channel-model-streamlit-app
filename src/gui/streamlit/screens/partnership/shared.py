# src/gui/streamlit/screens/partnership/shared.py

from decimal import Decimal
from typing import Sequence

import streamlit as st

from src.application.use_cases.partnership.partnership_model_dtos import WeightedBand

CODE_SOURCE = (
    "CY 2026 Medicare PFS national non-facility non-QP reference, GPCI 1.0; "
    "editable scenario input."
)
CODE_STATUS = (
    "Reference only; payer, locality, QP status, coverage and contract"
    " rates vary; checked December 3, 2026."
)


def decimal_from_widget(
        value: object,
) -> Decimal:
    return Decimal(str(value))


def percentage_input(
        label: str,
        default_percent: Decimal | int,
        key: str,
) -> Decimal:
    value = st.number_input(
        label,
        min_value=0.0,
        max_value=100.0,
        value=float(default_percent),
        step=0.25,
        format="%.2f",
        key=key,
    )
    return decimal_from_widget(value) / Decimal(100)


# Render weights with each weight permanently paired to its own bounds.
def render_weighted_bands(
        label: str,
        default_bands: Sequence[WeightedBand],
        key_prefix: str,
) -> tuple[WeightedBand, ...]:
    if not default_bands:
        raise ValueError("At least one weighted band is required")

    st.markdown(f"**{label}**")
    columns = st.columns(len(default_bands))
    editable_weights: list[Decimal] = []
    for index, band in enumerate(default_bands[:-1]):
        with columns[index]:
            editable_weights.append(
                percentage_input(
                    f"{band.minimum}–{band.maximum} (%)",
                    band.weight * Decimal(100),
                    f"{key_prefix}_{index}",
                )
            )

    remainder = Decimal(1) - sum(editable_weights, Decimal(0))
    final_band = default_bands[-1]
    display_key = f"{key_prefix}_remainder"
    with columns[-1]:
        st.session_state[display_key] = (
            f"{remainder * Decimal(100):.2f}%" if remainder >= 0 else "Fix weights"
        )
        st.text_input(
            f"{final_band.minimum}–{final_band.maximum} (%) · calculated",
            key=display_key,
            disabled=True,
        )

    weights = (*editable_weights, remainder)
    return tuple(
        WeightedBand(band.minimum, band.maximum, weight)
        for band, weight in zip(default_bands, weights, strict=True)
    )
