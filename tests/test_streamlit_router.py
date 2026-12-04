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
    assert page_defs[0][0].__self__ is ccc
    assert page_defs[0][0].__name__ == "render"
    assert page_defs[0][1] == {
        "title": "CCC Business Model",
        "url_path": "ccc",
        "default": True,
    }
    assert page_defs[1][0].__self__ is partnership
    assert page_defs[1][0].__name__ == "render"
    assert page_defs[1][1] == {
        "title": "Partnership Model",
        "url_path": "partnership",
        "default": False,
    }
    assert page_defs[2][0].__self__ is pca
    assert page_defs[2][0].__name__ == "render"
    assert page_defs[2][1] == {
        "title": "PCA Analysis Model",
        "url_path": "pca-analysis",
        "default": False,
    }
    assert calls["navigation_kwargs"] == {"position": "sidebar"}
    assert calls["ran"] is True
