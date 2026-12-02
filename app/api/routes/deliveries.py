from fastapi import APIRouter, Depends

from app.api.role_checks import require_manager
from app.schemas.delivery import Driver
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