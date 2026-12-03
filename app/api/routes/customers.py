from fastapi import APIRouter, Depends
from app.api.role_checks import require_customer
from app.schemas.user import User, UserPublic, ProfileUpdate
from app.services import customer_service

router = APIRouter(prefix="/customers/me", tags=["customers"])

@router.get("", response_model=UserPublic, summary="View my profile",
            responses={401: {"description": "Not signed in"}, 403: {"description": "Not a customer or account is deactivated"}})
def get_my_profile(user: User = Depends(require_customer)):
    return customer_service.get_profile(user.id)

@router.patch("", response_model=UserPublic, summary="Update my profile",
              responses={401: {"description": "Not signed in"}, 403: {"description": "Not a customer or account is deactivated"}})
def update_my_profile(payload: ProfileUpdate, user: User = Depends(require_customer)):
    return customer_service.update_profile(user.id, payload)

@router.delete("", response_model=UserPublic, summary="Close my account",
               responses={401: {"description": "Not signed in"}, 403: {"description": "Not a customer or account is deactivated"}})
def close_my_account(user: User = Depends(require_customer)):
    return customer_service.deactivate(user.id)