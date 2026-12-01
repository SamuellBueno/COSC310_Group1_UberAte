def sign_in(client, email):
    login = client.post("/auth/login", json={"email": email, "password": "Password123!"})
    return {"Authorization": f"Bearer {login.json()['session_id']}"}

def place_order(client):
    # alex orders one Dragon Roll from Kelowna Sushi, owned by owner.sushi
    alex = sign_in(client, "alex@uberate.test")
    cart = client.post("/cart/items", json={"menu_item_id": "M1", "quantity": 1}, headers=alex).json()
    return client.post("/checkout", json={"expected_total": cart["total"]}, headers=alex).json()["id"]

def set_status(client, order_id, status, email="owner.sushi@uberate.test"):
    return client.patch(f"/orders/{order_id}/status", json={"status": status}, headers=sign_in(client, email))

# changing status
def test_owner_moves_order_to_preparing_then_ready(client):
    order_id = place_order(client)
    assert set_status(client, order_id, "preparing").json()["status"] == "preparing"
    assert set_status(client, order_id, "ready").json()["status"] == "ready"

def test_skipping_a_step_returns_409(client):
    order_id = place_order(client)
    assert set_status(client, order_id, "ready").status_code == 409

def test_out_for_delivery_cannot_be_set_by_hand(client):
    order_id = place_order(client)
    assert set_status(client, order_id, "out_for_delivery").status_code == 400

def test_other_owner_cannot_change_the_order(client):
    order_id = place_order(client)
    assert set_status(client, order_id, "preparing", "owner.pizza@uberate.test").status_code == 403

def test_customer_cannot_change_status(client):
    order_id = place_order(client)
    assert set_status(client, order_id, "preparing", "alex@uberate.test").status_code == 403

# cancelling
def test_customer_cancels_a_placed_order(client):
    order_id = place_order(client)
    alex = sign_in(client, "alex@uberate.test")
    response = client.post(f"/orders/{order_id}/cancel", headers=alex)
    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"

def test_customer_cannot_cancel_once_preparing(client):
    order_id = place_order(client)
    set_status(client, order_id, "preparing")
    alex = sign_in(client, "alex@uberate.test")
    assert client.post(f"/orders/{order_id}/cancel", headers=alex).status_code == 400

def test_other_customer_cannot_cancel(client):
    order_id = place_order(client)
    blake = sign_in(client, "blake@uberate.test")
    assert client.post(f"/orders/{order_id}/cancel", headers=blake).status_code == 403

# who can see orders
def test_owner_only_sees_orders_from_their_restaurants(client):
    order_id = place_order(client)
    sushi = sign_in(client, "owner.sushi@uberate.test")
    pizza = sign_in(client, "owner.pizza@uberate.test")
    assert [o["id"] for o in client.get("/orders", headers=sushi).json()] == [order_id]
    assert client.get("/orders", headers=pizza).json() == []

def test_other_owner_cannot_open_the_order(client):
    order_id = place_order(client)
    pizza = sign_in(client, "owner.pizza@uberate.test")
    assert client.get(f"/orders/{order_id}", headers=pizza).status_code == 403

def test_cancelled_order_can_still_be_retrieved(client):
    order_id = place_order(client)
    alex = sign_in(client, "alex@uberate.test")
    client.post(f"/orders/{order_id}/cancel", headers=alex)
    saved = client.get(f"/orders/{order_id}", headers=alex).json()
    assert saved["status"] == "cancelled"
    assert saved["items"][0]["name"] == "Dragon Roll"

def test_owner_can_cancel_a_placed_order(client):
    order_id = place_order(client)
    owner = sign_in(client, "owner.sushi@uberate.test")
    response = client.post(f"/orders/{order_id}/cancel", headers=owner)
    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"

def test_owner_cannot_cancel_once_preparing(client):
    order_id = place_order(client)
    set_status(client, order_id, "preparing")
    owner = sign_in(client, "owner.sushi@uberate.test")
    assert client.post(f"/orders/{order_id}/cancel", headers=owner).status_code == 409


# admin
def test_admin_sees_every_order(client):
    order_id = place_order(client)
    admin = sign_in(client, "admin@uberate.test")
    assert [o["id"] for o in client.get("/orders", headers=admin).json()] == [order_id]

def test_admin_can_open_any_order(client):
    order_id = place_order(client)
    admin = sign_in(client, "admin@uberate.test")
    assert client.get(f"/orders/{order_id}", headers=admin).status_code == 200

def test_admin_can_change_status(client):
    order_id = place_order(client)
    assert set_status(client, order_id, "preparing", "admin@uberate.test").json()["status"] == "preparing"

def test_admin_can_cancel_a_placed_order(client):
    order_id = place_order(client)
    admin = sign_in(client, "admin@uberate.test")
    assert client.post(f"/orders/{order_id}/cancel", headers=admin).status_code == 200