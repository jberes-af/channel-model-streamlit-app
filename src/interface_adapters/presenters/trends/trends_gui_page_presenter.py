# path_file: src/interface_adapters/presenters/trends/trends_gui_page_presenter.py


from src.interface_adapters.view_models.trends.trends_gui_view_model import (
    SensorCandidateTimesViewModel,
    TrendsGuiPageViewModel,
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


class TrendsGuiPagePresenter:
    def present(
            self,
            *,
            mattress_start_end_times_view_model: tuple[SensorCandidateTimesViewModel, ...],
            candidate_start_trend_view_models: tuple[CandidateStartTrendViewModel, ...] = (),
            candidate_end_trend_view_models: tuple[CandidateEndTrendViewModel, ...] = (),
            candidate_span_duration_comparison_view_models: tuple[
                CandidateSpanDurationComparisonViewModel, ...
            ] = (),
    ) -> TrendsGuiPageViewModel:
        return TrendsGuiPageViewModel(
            mattress_pad_start_end_times_view_model=mattress_start_end_times_view_model,
            candidate_start_trend_view_models=candidate_start_trend_view_models,
            candidate_end_trend_view_models=candidate_end_trend_view_models,
            candidate_span_duration_comparison_view_models=(
                candidate_span_duration_comparison_view_models
            ),
        )
