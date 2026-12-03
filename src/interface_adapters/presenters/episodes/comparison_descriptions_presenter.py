# comparison_descriptions_presenter.py


from src.application.services.describe_data.description_dtos import (
    ComparisonDescriptionSummary,
    WindowComparisonTextDescription,
)
from src.application.use_cases.analysis.statistics.analyze_window_statistics_dtos import (
    WindowComparisonStatistics,
)
from src.interface_adapters.view_models.episodes.window_statistics_view_models import (
    ComparisonDescriptionLineViewModel,
    WindowComparisonDescriptionViewModel,
)


def present_comparison_description(
        description: WindowComparisonTextDescription | None,
        item: WindowComparisonStatistics,
        *,
        label: str,
) -> WindowComparisonDescriptionViewModel:
    summaries: tuple[tuple[str, ComparisonDescriptionSummary], ...] = (
        (
            "Median Comparison",
            description.median_comparison,
        ),
        (
            "Reference Middle-half",
            description.within_iqr_description,
        ),
        ("Reference Minimum", description.minimum_comparison),
        ("Reference Maximum", description.maximum_comparison),
    ) if description is not None else tuple()

    evaluation_window = item.windows.evaluation
    reference_window = item.windows.reference
    evaluation_statistics = item.evaluation.statistics
    reference_statistics = item.reference.statistics

    return WindowComparisonDescriptionViewModel(
        comparison_id=item.windows.name.value,
        label=label,
        evaluation_start_date=evaluation_window.start_date_local,
        evaluation_end_date=evaluation_window.end_date_local,
        evaluation_value=evaluation_statistics.median,
        evaluation_requested_window_count=(
            evaluation_window.requested_window_count
        ),
        evaluation_contributing_window_count=evaluation_statistics.count,
        reference_start_date=reference_window.start_date_local,
        reference_end_date=reference_window.end_date_local,
        reference_median=reference_statistics.median,
        reference_requested_window_count=(
            reference_window.requested_window_count
        ),
        reference_contributing_window_count=reference_statistics.count,
        median_difference=item.differences.median_delta,
        reference_p25=reference_statistics.p25,
        reference_p75=reference_statistics.p75,
        reference_minimum=reference_statistics.minimum_value,
        reference_maximum=reference_statistics.maximum_value,
        lines=tuple(
            ComparisonDescriptionLineViewModel(
                label=line_label,
                text=summary.description_text,
            )
            for line_label, summary in summaries
            if summary.greater_than_threshold
        ),
    )
