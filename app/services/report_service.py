from app.services import pricing
from app.repositories import order_repository
from app.schemas.order import Order, OrderStatus
from app.schemas.report import SalesSummary, TopItem, RestaurantRevenue

ALL_STATUSES: list[OrderStatus] = [
    "placed",
    "preparing",
    "ready",
    "out_for_delivery",
    "delivered",
    "cancelled",
]


def _delivered(orders: list[Order]) -> list[Order]:
    return [order for order in orders if order.status == "delivered"]


def build_summary(orders: list[Order]) -> SalesSummary:
    """Count orders per status and sum revenue from delivered orders only."""
    counts: dict[str, int] = {status: 0 for status in ALL_STATUSES}
    for order in orders:
        counts[order.status] += 1

    revenue = pricing.money(0)
    for order in _delivered(orders):
        revenue += pricing.money(order.total)

    return SalesSummary(
        delivered_orders=counts["delivered"],
        cancelled_orders=counts["cancelled"],
        revenue=float(revenue),
        orders_by_status=counts,
    )


def get_summary() -> SalesSummary:
    return build_summary(order_repository.load_orders())

def build_top_items(orders: list[Order]) -> list[TopItem]:
    """Aggregate sold item quantities from delivered orders; break ties by name."""
    sold: dict[str, int] = {}
    names: dict[str, str] = {}

    for order in _delivered(orders):
        for item in order.items:
            sold[item.menu_item_id] = sold.get(item.menu_item_id, 0) + item.quantity
            names[item.menu_item_id] = item.name  # keeps the snapshot name from the order

    items = [
        TopItem(menu_item_id=item_id, name=names[item_id], quantity_sold=sold[item_id])
        for item_id in sold
    ]
    items.sort(key=lambda item: (-item.quantity_sold, item.name))
    return items


def get_top_items() -> list[TopItem]:
    return build_top_items(order_repository.load_orders())

def build_restaurant_revenue(orders: list[Order]) -> list[RestaurantRevenue]:
    """Group delivered orders and revenue by restaurant; break ties by restaurant name."""
    counts: dict[str, int] = {}
    revenue: dict[str, pricing.Decimal] = {}
    names: dict[str, str] = {}

    for order in _delivered(orders):
        rid = order.restaurant_id
        counts[rid] = counts.get(rid, 0) + 1
        revenue[rid] = revenue.get(rid, pricing.money(0)) + pricing.money(order.total)
        names[rid] = order.restaurant_name

    rows = [
        RestaurantRevenue(
            restaurant_id=rid,
            restaurant_name=names[rid],
            delivered_orders=counts[rid],
            revenue=float(revenue[rid]),
        )
        for rid in counts
    ]
    rows.sort(key=lambda row: (-row.revenue, row.restaurant_name))
    return rows


def get_restaurant_revenue() -> list[RestaurantRevenue]:
    return build_restaurant_revenue(order_repository.load_orders())