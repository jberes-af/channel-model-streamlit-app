# tests/test_collection_share_donut_renderer.py

import pytest

from src.infrastructure.visualization.plotly.collection_share_donut_renderer import (
    PlotlyCollectionShareDonutRenderer,
)
from src.interface_adapters.view_models.common.charts_view_model import (
    CollectionShareDonutViewModel,
)


@pytest.mark.parametrize(
    "shares",
    [
        (50, 25, 25),
        (0, 0, 100),
        (100, 0, 0),
        (0, 100, 0),
    ],
)
def test_renderer_preserves_partner_order_and_exact_percentage_points(shares):
    figure = PlotlyCollectionShareDonutRenderer().render(
        CollectionShareDonutViewModel(*shares)
    )

    assert list(figure.data[0].labels) == [
        "Practitioner", "CCC", "Alerta Family"
    ]
    assert list(figure.data[0].values) == list(shares)
    assert figure.data[0].sort is False
    assert figure.data[0].hole == 0.55
    assert figure.data[0].showlegend is True
    assert figure.data[0].hovertemplate == (
        "<b>%{label}</b><br>%{value:.0f}%<extra></extra>"
    )
    assert figure.layout.paper_bgcolor == "rgba(0,0,0,0)"


def test_renderer_rejects_invalid_allocation_totals():
    with pytest.raises(ValueError, match="totaling 100"):
        PlotlyCollectionShareDonutRenderer().render(
            CollectionShareDonutViewModel(60, 50, -10)
        )
