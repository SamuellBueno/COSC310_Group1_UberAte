from app.services import pricing
from app.repositories import order_repository
from app.schemas.order import Order, OrderStatus
from app.schemas.report import SalesSummary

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