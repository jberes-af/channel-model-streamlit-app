# path_file: src/interface_adapters/controllers/analysis/mattress_analytics_controller.py

from src.application.use_cases.episodes.analyze_mattress.analyze_mattress_pad_episodes_dtos import (
    AnalyzeMattressPadEpisodesResult,
)
from src.application.use_cases.analysis.mattress.start_end_times_dtos import (
    AnalyzeMattressPadStartEndTimesRequest,
    AnalyzeMattressPadStartEndTimesResult,
)
from src.application.use_cases.analysis.mattress.analyze_mattress_start_end_times_use_case import (
    AnalyzeMattressPadStartEndTimesUseCase
)
from src.application.use_cases.analysis.mattress.candidate_start_trend_analysis import (
    CandidateStartTrendAnalysis,
)
from src.application.use_cases.analysis.mattress.candidate_end_trend_analysis import (
    CandidateEndTrendAnalysis,
)
from src.application.services.episodes.candidate_span_duration_comparison import (
    CandidateSpanDurationComparisonService,
)
from src.interface_adapters.view_models.trends.mattress_times_view_model import (
    SensorCandidateTimesViewModel
)
from src.interface_adapters.view_models.trends.trends_gui_view_model import (
    TrendsGuiPageViewModel,
)
from src.interface_adapters.presenters.trends.mattress_times_presenter import (
    CandidateTimesPresenter
)
from src.interface_adapters.presenters.trends.trends_gui_page_presenter import (
TrendsGuiPagePresenter
)
from src.interface_adapters.presenters.trends.candidate_start_trend_presenter import (
    CandidateStartTrendPresenter,
)
from src.interface_adapters.presenters.trends.candidate_end_trend_presenter import (
    CandidateEndTrendPresenter,
)
from src.interface_adapters.presenters.trends.span_duration_comparison_presenter import (
    CandidateSpanDurationComparisonPresenter,
)



class MattressSensorAnalyticsController:

    def __init__(
            self,
            use_case: AnalyzeMattressPadStartEndTimesUseCase,
            candidate_start_end_times_presenter: CandidateTimesPresenter,
            trends_gui_page_presenter: TrendsGuiPagePresenter,
            candidate_start_trend_analysis: CandidateStartTrendAnalysis,
            candidate_start_trend_presenter: CandidateStartTrendPresenter,
            candidate_end_trend_analysis: CandidateEndTrendAnalysis,
            candidate_end_trend_presenter: CandidateEndTrendPresenter,
            candidate_span_duration_comparison_service: CandidateSpanDurationComparisonService,
            candidate_span_duration_comparison_presenter: CandidateSpanDurationComparisonPresenter,
    ) -> None:
        self._use_case = use_case
        self._candidate_times_presenter = candidate_start_end_times_presenter
        self._trends_page_presenter = trends_gui_page_presenter
        self._candidate_start_trend_analysis = candidate_start_trend_analysis
        self._candidate_start_trend_presenter = candidate_start_trend_presenter
        self._candidate_end_trend_analysis = candidate_end_trend_analysis
        self._candidate_end_trend_presenter = candidate_end_trend_presenter
        self._candidate_span_duration_comparison_service = (
            candidate_span_duration_comparison_service
        )
        self._candidate_span_duration_comparison_presenter = (
            candidate_span_duration_comparison_presenter
        )

    def run_app(
            self,
            analyses: tuple[AnalyzeMattressPadEpisodesResult, ...],
    ) -> TrendsGuiPageViewModel:
        request = AnalyzeMattressPadStartEndTimesRequest(
            analyses=analyses,
        )

        result: AnalyzeMattressPadStartEndTimesResult = (
            self._use_case.execute(request=request)
        )

        mattress_candidate_times_view_model: tuple[SensorCandidateTimesViewModel, ...] = (
            self._candidate_times_presenter.present(result=result)
        )

        candidate_start_trend_results = self._candidate_start_trend_analysis.execute(
            analyses=analyses,
        )
        candidate_start_trend_view_models = self._candidate_start_trend_presenter.present(
            candidate_start_trend_results,
        )
        candidate_end_trend_results = self._candidate_end_trend_analysis.execute(
            analyses=analyses,
        )
        candidate_end_trend_view_models = self._candidate_end_trend_presenter.present(
            candidate_end_trend_results,
        )
        candidate_span_duration_results = (
            self._candidate_span_duration_comparison_service.compare(analyses)
        )
        candidate_span_duration_view_models = (
            self._candidate_span_duration_comparison_presenter.present(
                candidate_span_duration_results
            )
        )

        trends_gui_view_model: TrendsGuiPageViewModel = (
            self._trends_page_presenter.present(
                mattress_start_end_times_view_model=mattress_candidate_times_view_model,
                candidate_start_trend_view_models=candidate_start_trend_view_models,
                candidate_end_trend_view_models=candidate_end_trend_view_models,
                candidate_span_duration_comparison_view_models=(
                    candidate_span_duration_view_models
                ),
            )
        )

        return trends_gui_view_model
