import json


def sign_in(client, email):
    login = client.post("/auth/login", json={"email": email, "password": "Password123!"})
    return {"Authorization": f"Bearer {login.json()['session_id']}"}


def save_delivered_order(isolated_data):
    order = {
        "id": "O1",
        "status": "delivered",
        "created_at": "2026-11-20T10:00:00+00:00",
        "customer_id": "U4",
        "restaurant_id": "A1",
        "restaurant_name": "Kelowna Sushi",
        "delivery_address": "1000 KLO Rd, Kelowna",
        "items": [{"menu_item_id": "M1", "name": "Dragon Roll", "unit_price": 14.0, "quantity": 2}],
        "subtotal": 28.0,
        "delivery_fee": 3.99,
        "total": 31.99,
    }
    (isolated_data / "orders.json").write_text(json.dumps([order]), encoding="utf-8")


def test_summary_on_an_empty_system_returns_zeros(client):
    admin = sign_in(client, "admin@uberate.test")
    assert client.get("/reports/summary", headers=admin).json()["revenue"] == 0.0


def test_summary_reads_the_saved_orders(client, isolated_data):
    save_delivered_order(isolated_data)
    admin = sign_in(client, "admin@uberate.test")
    summary = client.get("/reports/summary", headers=admin).json()
    assert summary["orders_by_status"]["delivered"] == 1
    assert summary["revenue"] == 31.99


def test_summary_does_not_change_the_orders_file(client, isolated_data):
    save_delivered_order(isolated_data)
    before = (isolated_data / "orders.json").read_text(encoding="utf-8")
    admin = sign_in(client, "admin@uberate.test")
    client.get("/reports/summary", headers=admin)
    assert (isolated_data / "orders.json").read_text(encoding="utf-8") == before


def test_owner_cannot_open_reports(client):
    owner = sign_in(client, "owner.sushi@uberate.test")
    assert client.get("/reports/summary", headers=owner).status_code == 403


def test_customer_cannot_open_reports(client):
    alex = sign_in(client, "alex@uberate.test")
    assert client.get("/reports/summary", headers=alex).status_code == 403

def test_top_items_on_an_empty_system_returns_empty_list(client):
    admin = sign_in(client, "admin@uberate.test")
    assert client.get("/reports/top-items", headers=admin).json() == []


def test_top_items_reads_the_saved_orders(client, isolated_data):
    save_delivered_order(isolated_data)
    admin = sign_in(client, "admin@uberate.test")
    top = client.get("/reports/top-items", headers=admin).json()
    assert top == [{"menu_item_id": "M1", "name": "Dragon Roll", "quantity_sold": 2}]


def test_top_items_does_not_change_the_orders_file(client, isolated_data):
    save_delivered_order(isolated_data)
    before = (isolated_data / "orders.json").read_text(encoding="utf-8")
    admin = sign_in(client, "admin@uberate.test")
    client.get("/reports/top-items", headers=admin)
    assert (isolated_data / "orders.json").read_text(encoding="utf-8") == before

def test_unauthenticated_user_cannot_open_top_items(client):
    assert client.get("/reports/top-items").status_code == 401


def test_owner_cannot_open_top_items(client):
    owner = sign_in(client, "owner.sushi@uberate.test")
    assert client.get("/reports/top-items", headers=owner).status_code == 403


def test_customer_cannot_open_top_items(client):
    alex = sign_in(client, "alex@uberate.test")
    assert client.get("/reports/top-items", headers=alex).status_code == 403

def test_restaurant_revenue_on_an_empty_system_returns_empty_list(client):
    admin = sign_in(client, "admin@uberate.test")
    assert client.get("/reports/restaurants", headers=admin).json() == []


def test_restaurant_revenue_reads_the_saved_orders(client, isolated_data):
    save_delivered_order(isolated_data)
    admin = sign_in(client, "admin@uberate.test")
    rows = client.get("/reports/restaurants", headers=admin).json()
    assert rows == [
        {
            "restaurant_id": "A1",
            "restaurant_name": "Kelowna Sushi",
            "delivered_orders": 1,
            "revenue": 31.99,
        }
    ]


def test_restaurant_revenue_does_not_change_the_orders_file(client, isolated_data):
    save_delivered_order(isolated_data)
    before = (isolated_data / "orders.json").read_text(encoding="utf-8")
    admin = sign_in(client, "admin@uberate.test")
    client.get("/reports/restaurants", headers=admin)
    assert (isolated_data / "orders.json").read_text(encoding="utf-8") == before


def test_unauthenticated_user_cannot_open_restaurant_revenue(client):
    assert client.get("/reports/restaurants").status_code == 401


def test_owner_cannot_open_restaurant_revenue(client):
    owner = sign_in(client, "owner.sushi@uberate.test")
    assert client.get("/reports/restaurants", headers=owner).status_code == 403


def test_customer_cannot_open_restaurant_revenue(client):
    alex = sign_in(client, "alex@uberate.test")
    assert client.get("/reports/restaurants", headers=alex).status_code == 403
def test_unauthenticated_user_cannot_open_reports(client):
    assert client.get("/reports/summary").status_code == 401
