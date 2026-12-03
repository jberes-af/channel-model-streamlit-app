# path_file: src/gui/streamlit/screens/episodes/tables_statistics.py

import pandas as pd
import streamlit as st

from src.interface_adapters.view_models.episodes.window_statistics_view_models import (
    # MeasureStatisticsViewModel,
    StatisticsTableViewModel,
)


def render_statistics_table(
        table: StatisticsTableViewModel,
) -> None:
    st.markdown(f"**{table.title}**")
    # for caption in table.column_captions:
        # st.caption(caption)

    value_columns = [f"period_{index}" for index, _ in enumerate(table.columns)]
    frame = pd.DataFrame(
        [(row.label, *row.values) for row in table.rows],
        columns=["statistic", *value_columns],
    )

    styled = frame.style.format(
        "{:,.2f}",
        subset=value_columns,
        na_rep="—",
    )

    percentage_rows = [
        index for index, row in enumerate(table.rows) if row.is_percentage
    ]
    if percentage_rows:
        styled = styled.format(
            "{:+.1%}",
            subset=pd.IndexSlice[percentage_rows, value_columns],
            na_rep="—",
        )

    column_config = {"statistic": st.column_config.Column(table.row_header)}
    captions = table.column_captions or tuple("" for _ in table.columns)
    column_config.update(
        {
            key: st.column_config.Column(label, help=caption or None)
            for key, label, caption in zip(
                value_columns,
                table.columns,
                captions,
                strict=True,
            )
        }
    )

    st.dataframe(styled, hide_index=True, column_config=column_config)


