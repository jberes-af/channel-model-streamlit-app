# tests/test_streamlit_router.py
from types import SimpleNamespace

from src.gui.streamlit.routing import router


def test_router_registers_only_bound_render_methods_in_sidebar(monkeypatch):
    calls = {}

    class PageObject:
        def render(self):
            return None

    ccc = PageObject()
    partnership = PageObject()
    pca = PageObject()
    scenario = PageObject()
    page_defs = []

    def page(callable_, **kwargs):
        page_defs.append((callable_, kwargs))
        return (callable_, kwargs)

    selected = SimpleNamespace(run=lambda: calls.update(ran=True))

    def navigation(pages, **kwargs):
        calls["pages"] = pages
        calls["navigation_kwargs"] = kwargs
        return selected

    monkeypatch.setattr(router.st, "Page", page)
    monkeypatch.setattr(router.st, "navigation", navigation)
    router._validate_pages("pca_scenario_comparison")
    router.run_router("pca_model", ccc, partnership, pca, scenario)

    assert len(page_defs) == 4
    expected_pages = {
        "CCC Business Model": (
            ccc,
            {"title": "CCC Business Model", "url_path": "ccc", "default": False, "visibility": "hidden"},
        ),
        ":material/handshake: Partnership Model": (
            partnership,
            {
                "title": ":material/handshake: Partnership Model",
                "url_path": "partnership",
                "default": False,
                "visibility": "hidden",
            },
        ),
        "PCA Analysis Model": (
            pca,
            {
                "title": "PCA Analysis Model",
                "url_path": "pca_model-analysis",
                "default": True,
            },
        ),
        "PCA Scenario Comparison": (
            scenario,
            {
                "title": "PCA Scenario Comparison",
                "url_path": "pca_model-scenario-pca_comparison",
                "default": False,
            },
        ),
    }
    assert [kwargs["title"] for _, kwargs in page_defs] == [
        "PCA Analysis Model",
        "PCA Scenario Comparison",
        ":material/handshake: Partnership Model",
        "CCC Business Model",
    ]
    visible_titles = [
        kwargs["title"] for _, kwargs in page_defs
        if kwargs.get("visibility") != "hidden"
    ]
    assert visible_titles == ["PCA Analysis Model", "PCA Scenario Comparison"]
    for render_method, kwargs in page_defs:
        page_object, expected_kwargs = expected_pages[kwargs["title"]]
        assert render_method.__self__ is page_object
        assert render_method.__name__ == "render"
        assert kwargs == expected_kwargs
    assert calls["navigation_kwargs"] == {"position": "sidebar"}
    assert calls["ran"] is True
