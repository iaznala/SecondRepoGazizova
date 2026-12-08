def test_ui_routes_exist():
    from app.api.web import router

    paths = {
        (route.path, method)
        for route in router.routes
        for method in getattr(route, "methods", [])
    }

    expected = [
        ("/ui/", "GET"),
        ("/ui/new", "GET"),
        ("/ui/new", "POST"),
        ("/ui/{id}", "GET"),
        ("/ui/{id}/edit", "GET"),
        ("/ui/{id}/edit", "POST"),
        ("/ui/{id}/delete", "POST"),
    ]

    for route in expected:
        assert route in paths