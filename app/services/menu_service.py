from app.core.errors import BusinessRuleError, ConflictError, NotFoundError
from app.repositories import menu_item_repository, restaurant_repository
from app.schemas.menu_item import MenuItem, MenuItemCreate, MenuItemUpdate
from app.schemas.restaurant import Restaurant
from app.schemas.user import User
from app.services.access import ensure_can_manage


def _require_restaurant(restaurant_id: str) -> Restaurant:
    restaurant = restaurant_repository.get_by_id(restaurant_id)
    if restaurant is None:
        raise NotFoundError("Restaurant not found")
    return restaurant


def _require_menu_item(item_id: str, message: str = "Menu item not found") -> MenuItem:
    item = menu_item_repository.get_by_id(item_id)
    if item is None:
        raise NotFoundError(message)
    return item


def _ensure_name_is_free(
    restaurant_id: str, name: str, exclude_item_id: str | None = None
) -> None:
    target = name.lower()
    for item in menu_item_repository.list_by_restaurant(restaurant_id):
        if item.id != exclude_item_id and item.name.lower() == target:
            raise ConflictError(f"This menu already has a dish named '{name}'")


def get_menu_items_for_restaurant(restaurant_id: str) -> list[MenuItem]:
    _require_restaurant(restaurant_id)

    items = menu_item_repository.list_by_restaurant(restaurant_id)
    active_items = [item for item in items if item.active]
    return sorted(active_items, key=lambda item: (item.category.lower(), item.name.lower()))


def get_menu_item(item_id: str) -> MenuItem:
    return _require_menu_item(item_id)


def add_menu_item(restaurant_id: str, payload: MenuItemCreate, actor: User) -> MenuItem:
    restaurant = _require_restaurant(restaurant_id)
    ensure_can_manage(actor, restaurant)
    _ensure_name_is_free(restaurant_id, payload.name)

    return menu_item_repository.add(restaurant_id, payload)


def update_menu_item(item_id: str, payload: MenuItemUpdate, actor: User) -> MenuItem:
    changes = payload.model_dump(exclude_unset=True, exclude_none=True)
    if not changes:
        raise BusinessRuleError("Send at least one field to update")

    item = _require_menu_item(item_id)
    restaurant = _require_restaurant(item.restaurant_id)
    ensure_can_manage(actor, restaurant)

    if "name" in changes:
        _ensure_name_is_free(item.restaurant_id, changes["name"], exclude_item_id=item_id)

    return menu_item_repository.update(item_id, changes)


def deactivate_menu_item(item_id: str, actor: User) -> MenuItem:
    item = _require_menu_item(item_id, message=f"Menu item {item_id} not found")
    restaurant = _require_restaurant(item.restaurant_id)
    ensure_can_manage(actor, restaurant)

    updated = menu_item_repository.update(item_id, {"active": False, "available": False})
    if updated is None:
        raise NotFoundError(f"Menu item {item_id} not found")
    return updated