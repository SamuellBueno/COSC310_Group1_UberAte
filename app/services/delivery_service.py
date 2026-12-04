from app.core.errors import BusinessRuleError, ConflictError, NotFoundError
from app.repositories import delivery_repository, driver_repository
from app.schemas.delivery import Delivery, Driver
from app.schemas.user import User
from app.services import order_service

def list_drivers() -> list[Driver]:
    """Return all drivers and their availability."""
    return driver_repository.load_drivers()


def create_delivery(order_id: str, actor: User) -> Delivery:
    """Create a pending delivery for a ready order."""

    order = order_service.get_order_for(order_id, actor)

    if order.status != "ready":
        raise BusinessRuleError("A delivery can only be created for a ready order.")

    if delivery_repository.get_active_for_order(order_id) is not None:
        raise ConflictError(f"Order '{order_id}' already has an active delivery.")

    return delivery_repository.add(order_id)


def _get_delivery_or_404(delivery_id: str) -> Delivery:
    """Retrieve a delivery or raise an error if it does not exist."""
    delivery = delivery_repository.get_by_id(delivery_id)

    if delivery is None:
        raise NotFoundError(f"Delivery '{delivery_id}' does not exist.")

    return delivery


def _check_staff_access(delivery: Delivery, actor: User) -> None:
    """Verify that the actor has access to the associated order."""
    order_service.get_order_for(delivery.order_id, actor)


def get_delivery(delivery_id: str, actor: User) -> Delivery:
    """Retrieve a delivery after verifying access permissions."""
    delivery = _get_delivery_or_404(delivery_id)
    _check_staff_access(delivery, actor)

    return delivery


def get_delivery_for_order(order_id: str, actor: User) -> Delivery:
    """Retrieve an order's delivery after verifying access permissions."""
    order_service.get_order_for(order_id, actor)

    delivery = delivery_repository.get_by_order_id(order_id)

    if delivery is None:
        raise NotFoundError(f"No delivery exists for order '{order_id}'.")

    return delivery


def assign_driver(delivery_id: str, driver_id: str, actor: User) -> Delivery:
    """Assign an available driver to a pending delivery."""
    delivery = _get_delivery_or_404(delivery_id)
    _check_staff_access(delivery, actor)

    if delivery.status != "pending":
        raise ConflictError("A driver can only be assigned to a pending delivery.")

    driver = driver_repository.get_by_id(driver_id)

    if driver is None:
        raise NotFoundError(f"Driver '{driver_id}' does not exist.")

    if not driver.is_available:
        raise ConflictError(f"Driver '{driver_id}' is already on a delivery.")

    driver_repository.set_available(driver_id, False)

    try:
        return delivery_repository.update(delivery_id, "assigned", driver_id)
    except Exception:
        # Restore driver availability if saving the delivery fails.
        driver_repository.set_available(driver_id, True)
        raise


def start_delivery(delivery_id: str, actor: User) -> Delivery:
    """Start an assigned delivery and update the associated order."""
    delivery = _get_delivery_or_404(delivery_id)
    _check_staff_access(delivery, actor)

    if delivery.status != "assigned":
        raise ConflictError("A delivery can only start once a driver is assigned.")

    order_service.move_order(delivery.order_id, "out_for_delivery")

    try:
        return delivery_repository.update(
            delivery_id, "in_progress", delivery.driver_id
        )
    except Exception:
        # Restore the previous order status if saving the delivery fails.
        order_service.force_status(delivery.order_id, "ready")
        raise


def complete_delivery(delivery_id: str, actor: User) -> Delivery:
    """Complete a delivery, update the order, and free the driver."""
    delivery = _get_delivery_or_404(delivery_id)
    _check_staff_access(delivery, actor)

    if delivery.status != "in_progress":
        raise ConflictError("Only a delivery in progress can be completed.")

    order_service.move_order(delivery.order_id, "delivered")

    try:
        updated = delivery_repository.update(
            delivery_id, "completed", delivery.driver_id
        )
    except Exception:
        # Restore the previous order status if saving the delivery fails.
        order_service.force_status(delivery.order_id, "out_for_delivery")
        raise

    driver_repository.set_available(delivery.driver_id, True)

    return updated