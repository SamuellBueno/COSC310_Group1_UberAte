from app.main import app

def all_routes():
    # every route listed in /docs
    routes = []
    for path, methods in app.openapi()["paths"].items():
        for method, info in methods.items():
            routes.append((method, path, info))
    return routes

def test_secured_routes_document_401_and_403():
    # routes that need a sign in have security
    missing = []
    for method, path, info in all_routes():
        if "security" in info and ("401" not in info["responses"] or "403" not in info["responses"]):
            missing.append(f"{method} {path}")
    assert missing == []

def test_secured_routes_return_401_without_a_token(client):
    wrong = []
    for method, path, info in all_routes():
        if "security" not in info:
            continue
        # fill in ids so the url is real
        path = path.replace("{restaurant_id}", "A1").replace("{item_id}", "M1").replace("{menu_item_id}", "M1")
        path = path.replace("{order_id}", "O1").replace("{delivery_id}", "DL1")
        response = client.request(method.upper(), path)
        if response.status_code != 401:
            wrong.append(f"{method} {path} gave {response.status_code}")
    assert wrong == []

def test_only_expected_routes_are_public():
    # routes anyone can use without signing in
    public = [f"{method} {path}" for method, path, info in all_routes() if "security" not in info]
    assert sorted(public) == sorted([
        "get /health",
        "get /restaurants",
        "get /restaurants/{restaurant_id}",
        "get /restaurants/{restaurant_id}/menu-items",
        "get /menu-items/{item_id}",
        "post /auth/register",
        "post /auth/login",
    ])