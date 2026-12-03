from fastapi import APIRouter, Depends

from app.api.role_checks import require_admin
from app.schemas.report import SalesSummary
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