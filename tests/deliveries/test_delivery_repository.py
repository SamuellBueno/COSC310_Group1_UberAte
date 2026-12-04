from app.repositories import delivery_repository

def test_add_delivery():
    """Verify that a new delivery is created and saved."""
    delivery = delivery_repository.add("O1")

    assert delivery.id == "DL1"
    assert delivery.order_id == "O1"
    assert delivery.status == "pending"
    assert delivery.driver_id is None
    assert delivery_repository.get_by_id(delivery.id) == delivery


def test_load_deliveries():
    """Verify that saved deliveries can be loaded."""
    first = delivery_repository.add("O1")
    second = delivery_repository.add("O2")

    assert delivery_repository.load_deliveries() == [first, second]


def test_get_existing_delivery():
    """Verify that an existing delivery can be retrieved."""
    delivery = delivery_repository.add("O1")

    assert delivery_repository.get_by_id(delivery.id) == delivery


def test_get_nonexistent_delivery():
    """Verify that an unknown delivery ID returns None."""
    assert delivery_repository.get_by_id("DL999") is None


def test_get_active_delivery():
    """Verify that an active delivery can be retrieved by order ID."""
    delivery = delivery_repository.add("O1")

    assert delivery_repository.get_active_for_order("O1") == delivery


def test_no_active_delivery():
    """Verify that an order without a delivery returns None."""
    assert delivery_repository.get_active_for_order("O999") is None


def test_completed_delivery_is_not_active():
    """Verify that completed deliveries are excluded from active deliveries."""
    delivery = delivery_repository.add("O1")

    delivery_repository.update(delivery.id, "completed", "D1")

    assert delivery_repository.get_active_for_order("O1") is None


def test_update_delivery():
    """Verify that delivery status and driver assignment are saved."""
    delivery = delivery_repository.add("O1")

    updated = delivery_repository.update(delivery.id, "assigned", "D1")

    assert updated.status == "assigned"
    assert updated.driver_id == "D1"
    assert delivery_repository.get_by_id(delivery.id) == updated


def test_update_nonexistent_delivery():
    """Verify that updating an unknown delivery returns None."""
    assert delivery_repository.update("DL999", "assigned", "D1") is None


def test_get_by_order_id():
    """Verify that a delivery can be retrieved by its order ID."""
    delivery = delivery_repository.add("O1")

    result = delivery_repository.get_by_order_id("O1")

    assert result == delivery


def test_get_by_order_id_not_found():
    """Verify that an unknown order ID returns None."""
    result = delivery_repository.get_by_order_id("O999")

    assert result is None


def test_get_by_order_id_returns_completed_delivery():
    """Verify that completed deliveries can be retrieved by order ID."""
    delivery = delivery_repository.add("O1")
    completed = delivery_repository.update(
        delivery.id, "completed", "D1"
    )

    result = delivery_repository.get_by_order_id("O1")

    assert result == completed
    assert result.status == "completed"