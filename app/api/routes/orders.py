from fastapi import APIRouter, Depends
from app.api.role_checks import get_current_user, require_manager
from app.schemas.order import Order, StatusUpdate
from app.schemas.user import User
from app.services import order_service

router = APIRouter(tags=["orders"])

@router.get("/orders", response_model=list[Order], summary="List orders",
            description="Customers get their own orders, owners get orders from their restaurants, admins get all. Newest first.",
            responses={401: {"description": "Not signed in"},
                       403: {"description": "Account is deactivated"}})
def list_orders(current_user: User = Depends(get_current_user)):
    return order_service.list_orders_for(current_user)

@router.get("/orders/{order_id}", response_model=Order, summary="Get one order",
            responses={401: {"description": "Not signed in"},
                       403: {"description": "The order belongs to another customer or another owner's restaurant"},
                       404: {"description": "No order exists with this ID"}})
def get_order(order_id: str, current_user: User = Depends(get_current_user)):
    return order_service.get_order_for(order_id, current_user)

@router.patch("/orders/{order_id}/status", response_model=Order, summary="Move an order to preparing or ready",
              responses={400: {"description": "That status can't be set here"},
                         401: {"description": "Not signed in"},
                         403: {"description": "Not an owner or admin, or not your restaurant"},
                         404: {"description": "No order exists with this ID"},
                         409: {"description": "The order can't move to that status from where it is"}})
def update_order_status(order_id: str, body: StatusUpdate, current_user: User = Depends(require_manager)):
    return order_service.update_status(order_id, body.status, current_user)

@router.post("/orders/{order_id}/cancel", response_model=Order, summary="Cancel an order",
             description="Customers can cancel their own order while it is placed. Owners and admins can cancel a placed order.",
             responses={400: {"description": "A customer tried to cancel after preparing started"},
                        401: {"description": "Not signed in"},
                        403: {"description": "Not your order or not your restaurant"},
                        404: {"description": "No order exists with this ID"},
                        409: {"description": "The order is past the point where it can be cancelled"}})
def cancel_order(order_id: str, current_user: User = Depends(get_current_user)):
    return order_service.cancel_order(order_id, current_user)