from fastapi import APIRouter, Depends

from app.api.role_checks import require_admin
from app.schemas.report import RestaurantRevenue, SalesSummary, TopItem
from app.schemas.user import User
from app.services import report_service

router = APIRouter(tags=["reports"])


@router.get(
    "/reports/summary",
    response_model=SalesSummary,
    summary="Order counts and revenue",
    description="Revenue only counts delivered orders.",
    responses={
        401: {"description": "Not signed in"},
        403: {"description": "Not an admin"},
    },
)
def sales_summary(current_user: User = Depends(require_admin)):
    return report_service.get_summary()

@router.get(
    "/reports/top-items",
    response_model=list[TopItem],
    summary="Most sold items",
    description="Counts delivered orders only. Ties are sorted by name.",
    responses={
        401: {"description": "Not signed in"},
        403: {"description": "Not an admin"},
    },
)
def top_items(current_user: User = Depends(require_admin)):
    return report_service.get_top_items()

@router.get(
    "/reports/restaurants",
    response_model=list[RestaurantRevenue],
    summary="Revenue per restaurant",
    description="Counts delivered orders only, biggest revenue first.",
    responses={
        401: {"description": "Not signed in"},
        403: {"description": "Not an admin"},
    },
)
def restaurant_revenue(current_user: User = Depends(require_admin)):
    return report_service.get_restaurant_revenue()