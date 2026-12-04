# tests/test_triangular_distribution_renderer.py

import pytest

from src.infrastructure.visualization.plotly.triangular_distribution_renderer import (
    PlotlyTriangularDistributionRenderer,
)
from src.interface_adapters.view_models.common.charts_view_model import (
    TriangularDistributionViewModel,
)


def triangle(minimum: int, mode: int, maximum: int):
    return TriangularDistributionViewModel(
        title="Preview",
        x_axis_label="Sessions per patient-month",
        minimum=minimum,
        mode=mode,
        maximum=maximum,
    )


def test_symmetric_and_asymmetric_triangles_have_continuous_density_vertices():
    renderer = PlotlyTriangularDistributionRenderer()
    symmetric = renderer.render(triangle(0, 5, 10))
    assert list(symmetric.data[0].x) == [0, 5, 10]
    assert list(symmetric.data[0].y) == [0, 0.2, 0]
    assert symmetric.data[0].fill == "tozeroy"
    assert symmetric.layout.yaxis.title.text == "Probability density"

    asymmetric = renderer.render(triangle(0, 2, 10))
    assert list(asymmetric.data[0].x) == [0, 2, 10]
    assert list(asymmetric.data[0].y) == [0, 0.2, 0]


@pytest.mark.parametrize(
    ("mode", "expected_y"),
    [(0, [0.2, 0]), (10, [0, 0.2])],
)
def test_endpoint_modes_have_non_degenerate_triangles(mode, expected_y):
    figure = PlotlyTriangularDistributionRenderer().render(triangle(0, mode, 10))
    assert list(figure.data[0].x) == [0, 10]
    assert list(figure.data[0].y) == expected_y


def test_all_equal_values_are_a_fixed_marker_without_a_density_trace():
    figure = PlotlyTriangularDistributionRenderer().render(triangle(4, 4, 4))
    assert len(figure.data) == 0
    assert len(figure.layout.shapes) == 1
    assert figure.layout.annotations[0].text == "Fixed value: 4"


def test_invalid_ordering_is_rejected_by_renderer():
    with pytest.raises(ValueError, match="minimum ≤ mode ≤ maximum"):
        PlotlyTriangularDistributionRenderer().render(triangle(4, 3, 8))
