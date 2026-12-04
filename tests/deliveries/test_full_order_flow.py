def sign_in(client, email):
    """Sign in a user and return their authorization headers."""
    response = client.post(
        "/auth/login",
        json={"email": email, "password": "Password123!"}
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['session_id']}"}


def test_order_goes_from_cart_to_delivered_and_shows_in_reports(client):
    """Verify the complete order fulfillment workflow."""
    alex = sign_in(client, "alex@uberate.test")
    owner = sign_in(client, "owner.sushi@uberate.test")
    admin = sign_in(client, "admin@uberate.test")

    # Customer adds items to the cart
    cart = client.post(
        "/cart/items",
        json={"menu_item_id": "M1", "quantity": 2},
        headers=alex
    )
    assert cart.status_code in (200, 201)

    # Customer checks out
    order = client.post(
        "/checkout",
        json={"expected_total": cart.json()["total"]},
        headers=alex
    )
    assert order.status_code == 201

    order_id = order.json()["id"]
    assert order.json()["status"] == "placed"

    # Restaurant owner begins preparing the order
    preparing = client.patch(
        f"/orders/{order_id}/status",
        json={"status": "preparing"},
        headers=owner
    )
    assert preparing.status_code == 200
    assert preparing.json()["status"] == "preparing"

    # Restaurant owner marks the order as ready
    ready = client.patch(
        f"/orders/{order_id}/status",
        json={"status": "ready"},
        headers=owner
    )
    assert ready.status_code == 200
    assert ready.json()["status"] == "ready"

    # Restaurant owner creates a delivery
    delivery = client.post(
        "/deliveries",
        json={"order_id": order_id},
        headers=owner
    )
    assert delivery.status_code == 201
    assert delivery.json()["status"] == "pending"
    assert delivery.json()["driver_id"] is None

    delivery_id = delivery.json()["id"]

    # Restaurant owner assigns a driver
    assigned = client.post(
        f"/deliveries/{delivery_id}/assign",
        json={"driver_id": "D2"},
        headers=owner
    )
    assert assigned.status_code == 200
    assert assigned.json()["status"] == "assigned"
    assert assigned.json()["driver_id"] == "D2"

    # Restaurant owner starts the delivery
    started = client.post(
        f"/deliveries/{delivery_id}/start",
        headers=owner
    )
    assert started.status_code == 200
    assert started.json()["status"] == "in_progress"

    # Customer sees that the order is out for delivery
    order = client.get(f"/orders/{order_id}", headers=alex)
    assert order.status_code == 200
    assert order.json()["status"] == "out_for_delivery"

    # Restaurant owner completes the delivery
    completed = client.post(
        f"/deliveries/{delivery_id}/complete",
        headers=owner
    )
    assert completed.status_code == 200
    assert completed.json()["status"] == "completed"

    # Customer sees that the order has been delivered
    order = client.get(f"/orders/{order_id}", headers=alex)
    assert order.status_code == 200
    assert order.json()["status"] == "delivered"

    # Verify all drivers are available again
    drivers = client.get("/drivers", headers=owner)
    assert drivers.status_code == 200
    assert all(driver["is_available"] for driver in drivers.json())

    # Administrator verifies the completed order appears in reports
    summary = client.get("/reports/summary", headers=admin)
    assert summary.status_code == 200
    assert summary.json()["orders_by_status"]["delivered"] == 1
    assert summary.json()["revenue"] == 31.99