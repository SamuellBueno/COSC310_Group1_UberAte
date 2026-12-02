from app.repositories import driver_repository

def test_load_drivers():
    """Verify that all seeded drivers are loaded."""
    drivers = driver_repository.load_drivers()

    assert len(drivers) == 3
    assert [driver.id for driver in drivers] == ["D1", "D2", "D3"]


def test_get_existing_driver():
    """Verify that an existing driver can be retrieved."""
    driver = driver_repository.get_by_id("D1")

    assert driver is not None
    assert driver.id == "D1"
    assert driver.is_available is True


def test_get_nonexistent_driver():
    """Verify that an unknown driver ID returns None."""
    assert driver_repository.get_by_id("D999") is None


def test_set_driver_unavailable():
    """Verify that a driver can be marked as unavailable."""
    driver_repository.set_available("D1", False)

    driver = driver_repository.get_by_id("D1")
    assert driver.is_available is False


def test_set_driver_available():
    """Verify that a busy driver can become available again."""
    driver_repository.set_available("D1", False)
    driver_repository.set_available("D1", True)

    driver = driver_repository.get_by_id("D1")
    assert driver.is_available is True