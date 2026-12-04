from fastapi import APIRouter, Depends
from app.api.role_checks import require_manager
from app.schemas.delivery import AssignRequest, Delivery, DeliveryCreate, Driver
from app.schemas.user import User
from app.services import delivery_service

router = APIRouter(tags=["Deliveries"])


@router.get(
    "/drivers",
    response_model=list[Driver],
    summary="List drivers",
    responses={
        401: {"description": "Not signed in"},
        403: {"description": "Not an owner or admin"},
    },
)
def list_drivers(current_user: User = Depends(require_manager)):
    """Return all drivers and their availability."""
    return delivery_service.list_drivers()


@router.post(
    "/deliveries",
    response_model=Delivery,
    status_code=201,
    summary="Create a delivery for a ready order",
    responses={
        400: {"description": "The order is not ready"},
        401: {"description": "Not signed in"},
        403: {"description": "Not authorized to manage this order"},
        404: {"description": "Order does not exist"},
        409: {"description": "The order already has an active delivery"},
    },
)
def create_delivery(
    body: DeliveryCreate,
    current_user: User = Depends(require_manager),
):
    """Create a delivery for a ready order."""
    return delivery_service.create_delivery(body.order_id, current_user)


@router.get(
    "/deliveries/{delivery_id}",
    response_model=Delivery,
    summary="Retrieve a delivery",
    responses={
        401: {"description": "Not signed in"},
        403: {"description": "Not authorized to access this delivery"},
        404: {"description": "Delivery does not exist"},
    },
)
def get_delivery(
    delivery_id: str,
    current_user: User = Depends(require_manager),
):
    """Retrieve a delivery by its ID."""
    return delivery_service.get_delivery(delivery_id, current_user)


@router.get(
    "/orders/{order_id}/delivery",
    response_model=Delivery,
    summary="Retrieve a delivery by order ID",
    responses={
        401: {"description": "Not signed in"},
        403: {"description": "Not authorized to access this order"},
        404: {"description": "Order or delivery does not exist"},
    },
)
def get_delivery_for_order(
    order_id: str,
    current_user: User = Depends(require_manager),
):
    """Retrieve the delivery associated with an order."""
    return delivery_service.get_delivery_for_order(order_id, current_user)


@router.post(
    "/deliveries/{delivery_id}/assign",
    response_model=Delivery,
    summary="Assign an available driver",
    responses={
        401: {"description": "Not signed in"},
        403: {"description": "Not authorized to manage this delivery"},
        404: {"description": "Delivery or driver does not exist"},
        409: {"description": "Delivery is not pending or driver is busy"},
    },
)
def assign_driver(
    delivery_id: str,
    body: AssignRequest,
    current_user: User = Depends(require_manager),
):
    """Assign an available driver to a pending delivery."""
    return delivery_service.assign_driver(
        delivery_id, body.driver_id, current_user
    )


@router.post(
    "/deliveries/{delivery_id}/start",
    response_model=Delivery,
    summary="Start an assigned delivery",
    responses={
        401: {"description": "Not signed in"},
        403: {"description": "Not authorized to manage this delivery"},
        404: {"description": "Delivery does not exist"},
        409: {"description": "Delivery cannot be started in its current state"},
    },
)
def start_delivery(
    delivery_id: str,
    current_user: User = Depends(require_manager),
):
    """Start an assigned delivery."""
    return delivery_service.start_delivery(delivery_id, current_user)


@router.post(
    "/deliveries/{delivery_id}/complete",
    response_model=Delivery,
    summary="Complete an in-progress delivery",
    responses={
        401: {"description": "Not signed in"},
        403: {"description": "Not authorized to manage this delivery"},
        404: {"description": "Delivery does not exist"},
        409: {"description": "Delivery is not in progress"},
    },
)
def complete_delivery(
    delivery_id: str,
    current_user: User = Depends(require_manager),
):
    """Complete a delivery and release its driver."""
    return delivery_service.complete_delivery(delivery_id, current_user)