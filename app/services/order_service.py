from app.repositories import order_repository, restaurant_repository
from app.core.errors import BusinessRuleError, NotFoundError, PermissionDeniedError
from app.schemas.order import Order
from app.schemas.user import User
from app.services import access, order_status

def get_order(order_id: str) -> Order:
    order = order_repository.get_by_id(order_id)

    if order is None:
        raise NotFoundError(f"Order '{order_id}' does not exist.")

    return order

def check_staff_access(order: Order, actor: User) -> None:
    # admins can manage any order
    # owners only orders from their own restaurants
    restaurant = restaurant_repository.get_by_id(order.restaurant_id)

    if restaurant is None:
        raise NotFoundError(f"Restaurant '{order.restaurant_id}' does not exist.")

    access.ensure_can_manage(actor, restaurant)

def list_my_orders(customer_id: str) -> list[Order]:
    return list(reversed(order_repository.list_by_customer(customer_id)))

def list_orders_for(actor: User) -> list[Order]:
    # customers see their own
    # admins see all
    # owners see orders from their restaurants
    if actor.role == "customer":
        return list_my_orders(actor.id)

    orders = order_repository.load_orders()

    if actor.role == "admin":
        return list(reversed(orders))

    if actor.role == "restaurant_owner":
        my_ids = [r.id for r in restaurant_repository.load_restaurants() if r.owner_id == actor.id]
        return list(reversed([order for order in orders if order.restaurant_id in my_ids]))

    raise PermissionDeniedError("You are not allowed to view orders.")

def get_my_order(order_id: str, customer_id: str) -> Order:
    order = get_order(order_id)

    if order.customer_id != customer_id:
        raise PermissionDeniedError("You can only view your own orders.")

    return order

def get_order_for(order_id: str, actor: User) -> Order:
    if actor.role == "customer":
        return get_my_order(order_id, actor.id)

    order = get_order(order_id)
    check_staff_access(order, actor)
    return order

def move_order(order_id: str, new_status: str) -> Order:
    # checks the move is allowed then saves it
    order = get_order(order_id)
    order_status.check_move(order.status, new_status)
    return order_repository.update_status(order_id, new_status)

def force_status(order_id: str, status: str) -> None:
    # skips the rules only for undoing a half finished delivery step
    order_repository.update_status(order_id, status)

def update_status(order_id: str, new_status: str, actor: User) -> Order:
    order = get_order(order_id)
    check_staff_access(order, actor)

    if new_status not in ["preparing", "ready"]:
        raise BusinessRuleError("Only preparing and ready can be set here.")

    return move_order(order_id, new_status)

def cancel_order(order_id: str, actor: User) -> Order:
    if actor.role == "customer":
        order = get_my_order(order_id, actor.id)
        if order.status != "placed":
            raise BusinessRuleError("You can only cancel an order that has not started preparing.")
    else:
        order = get_order(order_id)
        check_staff_access(order, actor)

    return move_order(order_id, "cancelled")