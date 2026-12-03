# path_file: src/interface_adapters/view_models/trends/span_duration_comparison_view_model.py

"""
Display-ready fields for one sensor's candidate-span duration comparison.
"""

from dataclasses import dataclass

"""
Recent · Nov 21, 2026–Nov 27, 2026: median 7h 57m; eligible durations 7 of 7 requested windows (7 loaded).

Preceding baseline · Nov 14, 2026–Nov 20, 2026: median 7h 40m; eligible durations 7 of 7 requested windows (7 loaded).
"""


@dataclass(frozen=True)
class ComparisonPeriodDescriptionViewModel:
    # concatenated_text: str
    label: str
    dates_start_end: str
    median_text: str
    eligible_requested_windows_ratio: str


@dataclass(frozen=True)
class CandidateSpanDurationComparisonViewModel:
    gateway_id: str
    sensor_id: str
    timezone_name: str
    heading: str
    recent_line: ComparisonPeriodDescriptionViewModel
    baseline_line: ComparisonPeriodDescriptionViewModel
    comparison_line: str
    # baseline_line: str
    # comparison_line: str
    baseline_middle_half_line: str
    coverage_line: str
