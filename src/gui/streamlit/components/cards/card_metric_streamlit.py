# path_file: src/gui/streamlit/components/cards/card_metric_streamlit.py

import streamlit as st

from src.interface_adapters.view_models.common.card_view_models import (
    MetricCardViewModel
)


def render_metric_cards(
        cards: tuple[MetricCardViewModel, ...],
        *,
        cards_per_row: int = 3,
) -> None:
    if cards_per_row < 1:
        raise ValueError("cards_per_row must be at least 1.")

    for start in range(0, len(cards), cards_per_row):
        row = cards[start: start + cards_per_row]
        columns = st.columns(cards_per_row)

        for column, card in zip(columns, row):
            column.metric(
                label=card.label,
                value=card.y,
                delta=card.delta,
                delta_color="off",
            )
