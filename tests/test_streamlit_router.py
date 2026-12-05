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
    router.run_router("ccc", ccc, partnership, pca)

    assert len(page_defs) == 3
    expected_pages = {
        "CCC Business Model": (
            ccc,
            {"title": "CCC Business Model", "url_path": "ccc", "default": True},
        ),
        "Partnership Model": (
            partnership,
            {
                "title": "Partnership Model",
                "url_path": "partnership",
                "default": False,
            },
        ),
        "PCA Analysis Model": (
            pca,
            {
                "title": "PCA Analysis Model",
                "url_path": "pca-analysis",
                "default": False,
            },
        ),
    }
    assert {kwargs["title"] for _, kwargs in page_defs} == set(expected_pages)
    for render_method, kwargs in page_defs:
        page_object, expected_kwargs = expected_pages[kwargs["title"]]
        assert render_method.__self__ is page_object
        assert render_method.__name__ == "render"
        assert kwargs == expected_kwargs
    assert calls["navigation_kwargs"] == {"position": "sidebar"}
    assert calls["ran"] is True
