# path_file: src/interface_adapters/view_models/trends/trends_gui_view_model.py

from dataclasses import dataclass

from src.interface_adapters.view_models.trends.mattress_times_view_model import (
    SensorCandidateTimesViewModel
)
from src.interface_adapters.view_models.trends.candidate_start_trend_view_model import (
    CandidateStartTrendViewModel,
)
from src.interface_adapters.view_models.trends.candidate_end_trend_view_model import (
    CandidateEndTrendViewModel,
)
from src.interface_adapters.view_models.trends.span_duration_comparison_view_model import (
    CandidateSpanDurationComparisonViewModel,
)


@dataclass(frozen=True)
class TrendsGuiPageViewModel:
    mattress_pad_start_end_times_view_model: tuple[SensorCandidateTimesViewModel, ...]
    candidate_start_trend_view_models: tuple[CandidateStartTrendViewModel, ...] = ()
    candidate_end_trend_view_models: tuple[CandidateEndTrendViewModel, ...] = ()
    candidate_span_duration_comparison_view_models: tuple[
        CandidateSpanDurationComparisonViewModel, ...
    ] = ()
