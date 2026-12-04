from app.core.errors import DataStoreError
from app.repositories import json_storage

# Helper functions for persistence failure tests
def sign_in(client, email):
    """Sign in and return authentication headers."""
    login = client.post(
        "/auth/login",
        json={"email": email, "password": "Password123!"},
    )
    assert login.status_code == 200

    return {"Authorization": f"Bearer {login.json()['session_id']}"}


def ready_order_with_delivery(client):
    """Create a ready order and its associated pending delivery."""
    alex = sign_in(client, "alex@uberate.test")
    owner = sign_in(client, "owner.sushi@uberate.test")

    cart = client.post(
        "/cart/items",
        json={"menu_item_id": "M1", "quantity": 1},
        headers=alex,
    )
    assert cart.status_code in (200, 201)

    order = client.post(
        "/checkout",
        json={"expected_total": cart.json()["total"]},
        headers=alex,
    )
    assert order.status_code == 201
    order_id = order.json()["id"]

    preparing = client.patch(
        f"/orders/{order_id}/status",
        json={"status": "preparing"},
        headers=owner,
    )
    assert preparing.status_code == 200

    ready = client.patch(
        f"/orders/{order_id}/status",
        json={"status": "ready"},
        headers=owner,
    )
    assert ready.status_code == 200

    delivery = client.post(
        "/deliveries",
        json={"order_id": order_id},
        headers=owner,
    )
    assert delivery.status_code == 201

    return order_id, delivery.json()["id"]


def make_file_fail(monkeypatch, bad_filename):
    """Simulate a persistence failure for a specific JSON file."""
    real_write = json_storage.write_list

    def write_that_fails(filename, records):
        if filename == bad_filename:
            raise DataStoreError(f"Could not save {filename}")

        real_write(filename, records)

    monkeypatch.setattr(json_storage, "write_list", write_that_fails)


# Persistence failure tests
def test_assign_failure_restores_driver_availability(client, monkeypatch):
    """Verify that a driver becomes available again if assignment fails."""
    order_id, delivery_id = ready_order_with_delivery(client)
    owner = sign_in(client, "owner.sushi@uberate.test")

    make_file_fail(monkeypatch, "deliveries.json")

    response = client.post(
        f"/deliveries/{delivery_id}/assign",
        json={"driver_id": "D1"},
        headers=owner,
    )

    assert response.status_code == 500

    # Verify that the driver is available again.
    drivers = client.get("/drivers", headers=owner).json()
    assert drivers[0]["is_available"] is True

    # Verify that the delivery remains pending and unassigned.
    delivery = client.get(
        f"/deliveries/{delivery_id}",
        headers=owner,
    ).json()

    assert delivery["status"] == "pending"
    assert delivery["driver_id"] is None


def test_start_failure_restores_order_status(client, monkeypatch):
    """Verify that the order returns to ready if starting a delivery fails."""
    order_id, delivery_id = ready_order_with_delivery(client)
    owner = sign_in(client, "owner.sushi@uberate.test")

    assigned = client.post(
        f"/deliveries/{delivery_id}/assign",
        json={"driver_id": "D1"},
        headers=owner,
    )
    assert assigned.status_code == 200

    make_file_fail(monkeypatch, "deliveries.json")

    response = client.post(
        f"/deliveries/{delivery_id}/start",
        headers=owner,
    )

    assert response.status_code == 500

    # Verify that the order returns to ready.
    order = client.get(
        f"/orders/{order_id}",
        headers=owner,
    ).json()

    assert order["status"] == "ready"

    # Verify that the delivery remains assigned.
    delivery = client.get(
        f"/deliveries/{delivery_id}",
        headers=owner,
    ).json()

    assert delivery["status"] == "assigned"
    assert delivery["driver_id"] == "D1"


def test_complete_failure_restores_order_status(client, monkeypatch):
    """Verify that the order returns to out_for_delivery if completion fails."""
    order_id, delivery_id = ready_order_with_delivery(client)
    owner = sign_in(client, "owner.sushi@uberate.test")

    assigned = client.post(
        f"/deliveries/{delivery_id}/assign",
        json={"driver_id": "D1"},
        headers=owner,
    )
    assert assigned.status_code == 200

    started = client.post(
        f"/deliveries/{delivery_id}/start",
        headers=owner,
    )
    assert started.status_code == 200

    make_file_fail(monkeypatch, "deliveries.json")

    response = client.post(
        f"/deliveries/{delivery_id}/complete",
        headers=owner,
    )

    assert response.status_code == 500

    # Verify that the order returns to out_for_delivery.
    order = client.get(
        f"/orders/{order_id}",
        headers=owner,
    ).json()

    assert order["status"] == "out_for_delivery"

    # Verify that the delivery remains in progress.
    delivery = client.get(
        f"/deliveries/{delivery_id}",
        headers=owner,
    ).json()

    assert delivery["status"] == "in_progress"
    assert delivery["driver_id"] == "D1"

    # Verify that the driver remains unavailable.
    drivers = client.get("/drivers", headers=owner).json()
    assert drivers[0]["is_available"] is False