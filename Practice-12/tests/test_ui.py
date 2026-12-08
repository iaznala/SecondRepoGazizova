from pathlib import Path

from app.main import app
from app.api.web import templates


def test_ui_routes_exist():
    from app.api.web import router
    paths = {(route.path, method) for route in router.routes for method in getattr(route, "methods", [])}
    for route in [
        ("/ui/", "GET"), ("/ui/new", "GET"), ("/ui/new", "POST"),
        ("/ui/{id}", "GET"), ("/ui/{id}/edit", "GET"),
        ("/ui/{id}/edit", "POST"), ("/ui/{id}/delete", "POST"),
    ]:
        assert route in paths


def test_templates_have_inheritance_and_forms():
    root = Path(templates.env.loader.searchpath[0])
    assert '{% extends "base.html" %}' in (root / "events.html").read_text(encoding="utf-8")
    assert '{% for event in events %}' in (root / "events.html").read_text(encoding="utf-8")
    assert 'method="post"' in (root / "form.html").read_text(encoding="utf-8")


def test_static_files_are_mounted():
    assert any(getattr(route, "name", None) == "static" for route in app.routes)
