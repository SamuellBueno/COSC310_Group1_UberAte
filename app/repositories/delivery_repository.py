from pydantic import ValidationError

from app.core.errors import DataStoreError
from app.repositories import json_storage
from app.schemas.delivery import Delivery, DeliveryStatus

FILENAME = "deliveries.json"

def load_deliveries() -> list[Delivery]:
    """Return all deliveries from the data file."""
    records = json_storage.read_list(FILENAME)

    try:
        return [Delivery.model_validate(record) for record in records]
    except ValidationError as exc:
        raise DataStoreError(f"Invalid record in {FILENAME}") from exc


def get_by_id(delivery_id: str) -> Delivery | None:
    """Return the delivery with the given ID, or None if not found."""
    for delivery in load_deliveries():
        if delivery.id == delivery_id:
            return delivery
    return None


def get_active_for_order(order_id: str) -> Delivery | None:
    """Return the active delivery for an order, or None if not found."""
    for delivery in load_deliveries():
        if delivery.order_id == order_id and delivery.status != "completed":
            return delivery
    return None


def get_by_order_id(order_id: str) -> Delivery | None:
    """Return the most recent delivery for an order, or None if not found."""
    for delivery in reversed(load_deliveries()):
        if delivery.order_id == order_id:
            return delivery
    return None


def add(order_id: str) -> Delivery:
    """Create and save a new pending delivery."""
    records = json_storage.read_list(FILENAME)

    delivery = Delivery(
        id=json_storage.next_id(records, "DL"),
        order_id=order_id,
        driver_id=None,
        status="pending",
    )

    records.append(delivery.model_dump())
    json_storage.write_list(FILENAME, records)

    return delivery


def update(delivery_id: str, status: DeliveryStatus, driver_id: str | None) -> Delivery | None:
    """Update a delivery's status and assigned driver."""
    records = json_storage.read_list(FILENAME)

    for record in records:
        if record["id"] == delivery_id:
            record["status"] = status
            record["driver_id"] = driver_id

            delivery = Delivery.model_validate(record)
            json_storage.write_list(FILENAME, records)

            return delivery

    return None