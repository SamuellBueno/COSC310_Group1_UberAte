# Helper functions for delivery tests
def sign_in(client, email):
    """Sign in and return authentication headers."""
    login = client.post(
        "/auth/login",
        json={"email": email, "password": "Password123!"},
    )
    assert login.status_code == 200

    return {"Authorization": f"Bearer {login.json()['session_id']}"}


def place_order(client):
    """Place an order as a customer and return its ID."""
    alex = sign_in(client, "alex@uberate.test")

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

    return order.json()["id"]


def ready_order(client):
    """Place an order and move it to ready."""
    order_id = place_order(client)
    owner = sign_in(client, "owner.sushi@uberate.test")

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

    return order_id


def order_status(client, order_id):
    """Retrieve the current status of an order."""
    alex = sign_in(client, "alex@uberate.test")
    response = client.get(f"/orders/{order_id}", headers=alex)

    assert response.status_code == 200
    return response.json()["status"]


def create(client, order_id, email="owner.sushi@uberate.test"):
    """Send a request to create a delivery."""
    return client.post(
        "/deliveries",
        json={"order_id": order_id},
        headers=sign_in(client, email),
    )

# Driver listing tests
def test_owner_can_list_drivers(client, owner_headers):
    """Verify that a restaurant owner can retrieve all seeded drivers."""
    response = client.get("/drivers", headers=owner_headers)

    assert response.status_code == 200

    drivers = response.json()

    assert [d["id"] for d in drivers] == ["D1", "D2", "D3"]
    assert all(d["is_available"] is True for d in drivers)


def test_admin_can_list_drivers(client):
    """Verify that an admin can retrieve all seeded drivers."""
    admin = sign_in(client, "admin@uberate.test")

    response = client.get("/drivers", headers=admin)

    assert response.status_code == 200
    assert len(response.json()) == 3


def test_customer_cannot_list_drivers(client):
    """Verify that customers cannot retrieve drivers."""
    customer = sign_in(client, "alex@uberate.test")

    response = client.get("/drivers", headers=customer)

    assert response.status_code == 403


def test_unauthenticated_user_cannot_list_drivers(client):
    """Verify that unauthenticated users cannot retrieve drivers."""
    response = client.get("/drivers")

    assert response.status_code == 401

# Delivery creation tests
def test_create_delivery_for_ready_order(client):
    """Verify that a delivery can be created for a ready order."""
    order_id = ready_order(client)
    response = create(client, order_id)

    assert response.status_code == 201
    assert response.json()["order_id"] == order_id
    assert response.json()["status"] == "pending"
    assert response.json()["driver_id"] is None


def test_cannot_create_delivery_for_unready_order(client):
    """Verify that a delivery cannot be created for a placed order."""
    order_id = place_order(client)
    response = create(client, order_id)

    assert response.status_code == 400


def test_cannot_create_duplicate_delivery(client):
    """Verify that an order cannot have two active deliveries."""
    order_id = ready_order(client)

    assert create(client, order_id).status_code == 201
    assert create(client, order_id).status_code == 409


def test_customer_cannot_create_delivery(client):
    """Verify that customers cannot create deliveries."""
    order_id = ready_order(client)
    response = create(client, order_id, "alex@uberate.test")

    assert response.status_code == 403


def test_other_owner_cannot_create_delivery(client):
    """Verify that owners cannot create deliveries for other restaurants."""
    order_id = ready_order(client)
    response = create(client, order_id, "owner.pizza@uberate.test")

    assert response.status_code == 403


# Delivery retrieval tests


def test_owner_can_retrieve_delivery(client, owner_headers):
    """Verify that an owner can retrieve their restaurant's delivery."""
    order_id = ready_order(client)
    delivery = create(client, order_id).json()

    response = client.get(
        f"/deliveries/{delivery['id']}",
        headers=owner_headers,
    )

    assert response.status_code == 200
    assert response.json() == delivery


def test_admin_can_retrieve_delivery(client):
    """Verify that an admin can retrieve a delivery."""
    delivery = create(client, ready_order(client)).json()
    admin = sign_in(client, "admin@uberate.test")

    response = client.get(
        f"/deliveries/{delivery['id']}",
        headers=admin,
    )

    assert response.status_code == 200
    assert response.json() == delivery


def test_other_owner_cannot_retrieve_delivery(client):
    """Verify that owners cannot retrieve another restaurant's delivery."""
    delivery = create(client, ready_order(client)).json()
    owner = sign_in(client, "owner.pizza@uberate.test")

    response = client.get(
        f"/deliveries/{delivery['id']}",
        headers=owner,
    )

    assert response.status_code == 403


def test_customer_cannot_retrieve_delivery(client):
    """Verify that customers cannot retrieve deliveries."""
    delivery = create(client, ready_order(client)).json()
    customer = sign_in(client, "alex@uberate.test")

    response = client.get(
        f"/deliveries/{delivery['id']}",
        headers=customer,
    )

    assert response.status_code == 403


def test_retrieve_nonexistent_delivery(client, owner_headers):
    """Verify that an unknown delivery ID returns 404."""
    response = client.get(
        "/deliveries/DL999",
        headers=owner_headers,
    )

    assert response.status_code == 404


# Driver assignment tests


def test_assign_available_driver(client, owner_headers):
    """Verify that an available driver can be assigned."""
    delivery = create(client, ready_order(client)).json()

    response = client.post(
        f"/deliveries/{delivery['id']}/assign",
        json={"driver_id": "D1"},
        headers=owner_headers,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "assigned"
    assert response.json()["driver_id"] == "D1"

    drivers = client.get("/drivers", headers=owner_headers).json()
    assert drivers[0]["is_available"] is False


def test_cannot_assign_busy_driver(client, owner_headers):
    """Verify that a busy driver cannot be assigned twice."""
    first = create(client, ready_order(client)).json()
    second = create(client, ready_order(client)).json()

    assigned = client.post(
        f"/deliveries/{first['id']}/assign",
        json={"driver_id": "D1"},
        headers=owner_headers,
    )
    assert assigned.status_code == 200

    response = client.post(
        f"/deliveries/{second['id']}/assign",
        json={"driver_id": "D1"},
        headers=owner_headers,
    )

    assert response.status_code == 409


def test_cannot_assign_nonexistent_driver(client, owner_headers):
    """Verify that assigning an unknown driver returns 404."""
    delivery = create(client, ready_order(client)).json()

    response = client.post(
        f"/deliveries/{delivery['id']}/assign",
        json={"driver_id": "D999"},
        headers=owner_headers,
    )

    assert response.status_code == 404


def test_cannot_reassign_delivery(client, owner_headers):
    """Verify that an assigned delivery cannot be assigned again."""
    delivery = create(client, ready_order(client)).json()

    assigned = client.post(
        f"/deliveries/{delivery['id']}/assign",
        json={"driver_id": "D1"},
        headers=owner_headers,
    )
    assert assigned.status_code == 200

    response = client.post(
        f"/deliveries/{delivery['id']}/assign",
        json={"driver_id": "D2"},
        headers=owner_headers,
    )

    assert response.status_code == 409


# Delivery start and completion tests


def test_cannot_start_delivery_without_driver(client, owner_headers):
    """Verify that a pending delivery cannot be started."""
    order_id = ready_order(client)
    delivery = create(client, order_id).json()

    response = client.post(
        f"/deliveries/{delivery['id']}/start",
        headers=owner_headers,
    )

    assert response.status_code == 409
    assert order_status(client, order_id) == "ready"


def test_start_delivery(client, owner_headers):
    """Verify that starting a delivery updates the associated order."""
    order_id = ready_order(client)
    delivery = create(client, order_id).json()

    assigned = client.post(
        f"/deliveries/{delivery['id']}/assign",
        json={"driver_id": "D1"},
        headers=owner_headers,
    )
    assert assigned.status_code == 200

    response = client.post(
        f"/deliveries/{delivery['id']}/start",
        headers=owner_headers,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"
    assert order_status(client, order_id) == "out_for_delivery"


def test_cannot_complete_unstarted_delivery(client, owner_headers):
    """Verify that a delivery cannot be completed before starting."""
    delivery = create(client, ready_order(client)).json()

    response = client.post(
        f"/deliveries/{delivery['id']}/complete",
        headers=owner_headers,
    )

    assert response.status_code == 409


def test_complete_delivery(client, owner_headers):
    """Verify that completing a delivery updates the order and frees the driver."""
    order_id = ready_order(client)
    delivery = create(client, order_id).json()

    assigned = client.post(
        f"/deliveries/{delivery['id']}/assign",
        json={"driver_id": "D1"},
        headers=owner_headers,
    )
    assert assigned.status_code == 200

    started = client.post(
        f"/deliveries/{delivery['id']}/start",
        headers=owner_headers,
    )
    assert started.status_code == 200

    response = client.post(
        f"/deliveries/{delivery['id']}/complete",
        headers=owner_headers,
    )

    assert response.status_code == 200
    assert response.json()["status"] == "completed"
    assert order_status(client, order_id) == "delivered"

    drivers = client.get("/drivers", headers=owner_headers).json()
    assert drivers[0]["is_available"] is True


# Delivery retrieval by order ID tests

def test_get_delivery_by_order_id(client):
    """Verify that an owner can retrieve a delivery by order ID."""
    order_id = ready_order(client)
    delivery = create(client, order_id)
    assert delivery.status_code == 201

    owner = sign_in(client, "owner.sushi@uberate.test")
    response = client.get(
        f"/orders/{order_id}/delivery", headers=owner
    )

    assert response.status_code == 200
    assert response.json() == delivery.json()


def test_get_delivery_by_order_id_as_admin(client):
    """Verify that an admin can retrieve a delivery by order ID."""
    order_id = ready_order(client)
    delivery = create(client, order_id)
    assert delivery.status_code == 201

    admin = sign_in(client, "admin@uberate.test")
    response = client.get(
        f"/orders/{order_id}/delivery", headers=admin
    )

    assert response.status_code == 200
    assert response.json() == delivery.json()


def test_get_delivery_by_order_id_no_delivery(client):
    """Verify that an order without a delivery returns 404."""
    order_id = ready_order(client)
    owner = sign_in(client, "owner.sushi@uberate.test")

    response = client.get(
        f"/orders/{order_id}/delivery", headers=owner
    )

    assert response.status_code == 404


def test_other_owner_cannot_get_delivery_by_order_id(client):
    """Verify that owners cannot retrieve another restaurant's delivery."""
    order_id = ready_order(client)
    assert create(client, order_id).status_code == 201

    owner = sign_in(client, "owner.pizza@uberate.test")

    response = client.get(
        f"/orders/{order_id}/delivery",
        headers=owner,
    )

    assert response.status_code == 403


def test_customer_cannot_get_delivery_by_order_id(client):
    """Verify that customers cannot retrieve deliveries by order ID."""
    order_id = ready_order(client)
    assert create(client, order_id).status_code == 201

    customer = sign_in(client, "alex@uberate.test")

    response = client.get(
        f"/orders/{order_id}/delivery",
        headers=customer,
    )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_get_delivery_by_order_id(client):
    """Verify that unauthenticated users cannot retrieve deliveries."""
    response = client.get("/orders/O1/delivery")

    assert response.status_code == 401


def test_get_delivery_by_unknown_order_id(client, owner_headers):
    """Verify that an unknown order ID returns 404."""
    response = client.get(
        "/orders/O999/delivery",
        headers=owner_headers,
    )

    assert response.status_code == 404


def test_get_completed_delivery_by_order_id(client, owner_headers):
    """Verify that completed deliveries can be retrieved by order ID."""
    order_id = ready_order(client)
    delivery = create(client, order_id)
    assert delivery.status_code == 201
    delivery_id = delivery.json()["id"]

    assigned = client.post(
        f"/deliveries/{delivery_id}/assign",
        json={"driver_id": "D1"},
        headers=owner_headers,
    )
    assert assigned.status_code == 200

    started = client.post(
        f"/deliveries/{delivery_id}/start",
        headers=owner_headers,
    )
    assert started.status_code == 200

    completed = client.post(
        f"/deliveries/{delivery_id}/complete",
        headers=owner_headers,
    )
    assert completed.status_code == 200

    response = client.get(
        f"/orders/{order_id}/delivery",
        headers=owner_headers,
    )

    assert response.status_code == 200
    assert response.json() == completed.json()
    assert response.json()["status"] == "completed"