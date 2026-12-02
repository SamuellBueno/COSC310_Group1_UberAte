def sign_in(client, email):
    """Sign in and return authentication headers."""
    login = client.post(
        "/auth/login",
        json={"email": email, "password": "Password123!"},
    )
    assert login.status_code == 200

    return {"Authorization": f"Bearer {login.json()['session_id']}"}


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