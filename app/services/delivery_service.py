from app.repositories import driver_repository
from app.schemas.delivery import Driver


def list_drivers() -> list[Driver]:
    """Return all drivers and their availability."""
    return driver_repository.load_drivers()