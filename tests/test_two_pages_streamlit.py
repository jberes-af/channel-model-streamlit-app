# tests/test_two_pages_streamlit.py
from pathlib import Path
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


def keyed(elements, key):
    return next(item for item in elements if item.key == key)


def test_two_pages_render_isolated_holders_and_run_only_on_click():
    app = AppTest.from_file(str(ROOT / "tests" / "streamlit_two_pages_app.py")).run()
    assert not app.exception
    assert any(x.value == "CCC Business Model" for x in app.title)
    part = AppTest.from_file(str(ROOT / "tests" / "streamlit_partnership_app.py")).run()
    assert not part.exception
    assert any(x.value == "Partnership Model" for x in part.title)
    assert part.session_state.get("partnership_run_count", 0) == 0
    keyed(part.number_input, "pm_initial").set_value(10.0).run()
    assert part.session_state.get("partnership_run_count", 0) == 0
    keyed(part.button, "pm_run").click().run()
    assert part.session_state["partnership_run_count"] == 1
    assert part.session_state["test_partnership_vm"] is not None
