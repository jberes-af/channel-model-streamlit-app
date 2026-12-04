# tests/test_architecture_boundaries.py
import os
import subprocess
import sys
from pathlib import Path
from decimal import Decimal as D

from src.application.use_cases.partnership.calculate_partnership_model_service import calculate_partnership_model
from src.gui.streamlit.state.session_view_model_holder import SessionViewModelHolder
from src.interface_adapters.presenters.partnership_model_presenter import (
    PartnershipModelPresenter, )
from src.interface_adapters.view_models.partnership_model_view_models import PartnershipModelViewModel
from src.interface_adapters.presenters.channel_baseline_presenter import ChannelBaselinePresenter
from src.main.compose_streamlit_app import build_streamlit_app

ROOT = Path(__file__).resolve().parents[1]


class MemorySink:
    def __init__(self):
        self.value = None

    def set(self, view_model):
        self.value = view_model


def test_application_builders_and_use_cases_run_in_fresh_streamlit_free_process():
    script = r'''
import builtins, json
original_import = builtins.__import__
def guarded_import(name, *args, **kwargs):
    if name == "streamlit" or name.startswith("src.gui"):
        raise AssertionError(f"application boundary imported {name}")
    return original_import(name, *args, **kwargs)
builtins.__import__ = guarded_import
from decimal import Decimal as D
from dataclasses import asdict
from src.main.compose_partnership_application import build_partnership_use_case
from src.application.use_cases.sales_channel import (
    CalculateChannelBaseCcmRpmUseCase, ChannelBaselineRequest, CptPrice, MinuteBand, WeightedMonths,
)
from test_partnership_model import request
partnership_response = build_partnership_use_case().execute(request())
baseline_request = ChannelBaselineRequest(
    patient_count=0, ccm_only=0, rpm_only=0, both=0,
    target_ccm_revenue_share=D(".7"), target_rpm_revenue_share=D(".3"),
    ccm_bands=(MinuteBand(0, 9, D(1)),), rpm_bands=(MinuteBand(0, 9, D(1)),),
    active_months=(WeightedMonths(12, D(1)),), rpm_interaction_probability=D(".85"),
    prices={c: CptPrice(D(1), "test") for c in ("99490", "99439", "99470", "99457", "99458")},
    collection_rate=D(1), ccm_staff_cost_per_hour=D(0), rpm_staff_cost_per_hour=D(0),
)
baseline_response = CalculateChannelBaseCcmRpmUseCase().execute(baseline_request)
assert baseline_response.total_management_revenue == 0
assert partnership_response.year == 2026
payload = json.dumps(asdict(partnership_response), default=str)
assert '"year": 2026' in payload
'''
    completed = subprocess.run(
        [sys.executable, "-c", script], cwd=ROOT,
        env={**os.environ, "PYTHONPATH": f"{ROOT};{ROOT / 'tests'}"},
        capture_output=True, text=True, check=False,
    )
    assert completed.returncode == 0, completed.stderr


def test_partnership_presenter_writes_plain_view_model_to_sink():
    from test_partnership_model import request

    sink = MemorySink()
    response = calculate_partnership_model(request())
    PartnershipModelPresenter(sink).present(response)
    assert isinstance(sink.value, PartnershipModelViewModel)
    assert sink.value.response == response


def test_baseline_presenter_writes_plain_view_model_to_sink():
    from src.application.use_cases.sales_channel import (
        ChannelBaselineRequest, CptPrice, MinuteBand, WeightedMonths, CalculateChannelBaseCcmRpmUseCase,
    )

    request = ChannelBaselineRequest(
        patient_count=0, ccm_only=0, rpm_only=0, both=0,
        target_ccm_revenue_share=D(".7"),
        target_rpm_revenue_share=D(".3"),
        ccm_bands=(MinuteBand(0, 9, D(1)),),
        rpm_bands=(MinuteBand(0, 9, D(1)),),
        active_months=(WeightedMonths(12, D(1)),),
        rpm_interaction_probability=D(".85"),
        prices={code: CptPrice(D(1), "test")
                for code in ("99490", "99439", "99470", "99457", "99458")},
        collection_rate=D(1),
        ccm_staff_cost_per_hour=D(0),
        rpm_staff_cost_per_hour=D(0),
    )
    sink = MemorySink()
    ChannelBaselinePresenter(sink).present(CalculateChannelBaseCcmRpmUseCase().execute(request))
    assert sink.value.response.patient_count == 0


def test_streamlit_composition_shares_each_page_sink_and_separates_pages():
    app = build_streamlit_app(ROOT)
    ccc = app._ccc_page
    partnership = app._partnership_page
    pca = app._pca_analysis_page
    assert ccc.controller._presenter._output is ccc.view_model_holder
    assert partnership.controller._presenter._output is partnership.view_model_holder
    assert pca.controller._presenter._output is pca.view_model_holder
    assert ccc.view_model_holder is not partnership.view_model_holder
    assert pca.view_model_holder not in (ccc.view_model_holder, partnership.view_model_holder)
    assert ccc.view_model_holder.key == "ccc_business_model_view_model"
    assert partnership.view_model_holder.key == "partnership_model_view_model"
    assert pca.view_model_holder.key == "pca_analysis_model_view_model"


def test_holder_reads_latest_value_isolates_keys_and_survives_reinitialization(monkeypatch):
    import streamlit as st

    state = {}
    monkeypatch.setattr(st, "session_state", state)
    ccc = SessionViewModelHolder("ccc_business_model_view_model")
    partnership = SessionViewModelHolder("partnership_model_view_model")
    first = object()
    latest = object()
    ccc.set(first)
    assert SessionViewModelHolder("ccc_business_model_view_model").get() is first
    ccc.set(latest)
    assert ccc.get() is latest
    assert partnership.get() is None
    partnership.set(first)
    assert ccc.get() is latest
    assert partnership.get() is first

    second_session = {}
    monkeypatch.setattr(st, "session_state", second_session)
    assert SessionViewModelHolder("ccc_business_model_view_model").get() is None
    SessionViewModelHolder("ccc_business_model_view_model").set(first)
    assert second_session != state
