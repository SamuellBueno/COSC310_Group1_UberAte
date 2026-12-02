from pydantic import ValidationError

from app.core.errors import DataStoreError
from app.repositories import json_storage
from app.schemas.delivery import Driver

FILENAME = "drivers.json"

def load_drivers() -> list[Driver]:
    """Return all drivers from the data file."""
    records = json_storage.read_list(FILENAME)

    try:
        return [Driver.model_validate(record) for record in records]
    except ValidationError as exc:
        raise DataStoreError(f"Invalid record in {FILENAME}") from exc


def get_by_id(driver_id: str) -> Driver | None:
    """Return the driver with the given ID, or None if not found."""
    for driver in load_drivers():
        if driver.id == driver_id:
            return driver
    return None


def set_available(driver_id: str, is_available: bool) -> None:
    """Update a driver's availability and save the change."""
    records = json_storage.read_list(FILENAME)

    for record in records:
        if record["id"] == driver_id:
            record["is_available"] = is_available

    json_storage.write_list(FILENAME, records)