from app.schemas.order import Order, OrderItem
from app.services.report_service import build_summary


def make_order(
    order_id: str,
    status: str,
    restaurant_id: str = "A1",
    restaurant_name: str = "Kelowna Sushi",
    items: list[tuple[str, str, int]] | None = None,
    total: float = 31.99,
) -> Order:
    if items is None:
        items = [("M1", "Dragon Roll", 2)]
    order_items = [
        OrderItem(menu_item_id=mid, name=name, unit_price=14.0, quantity=qty)
        for mid, name, qty in items
    ]
    return Order(
        id=order_id,
        status=status,
        created_at="2026-11-20T10:00:00+00:00",
        customer_id="U4",
        restaurant_id=restaurant_id,
        restaurant_name=restaurant_name,
        delivery_address="1 Test St",
        items=order_items,
        subtotal=total,
        delivery_fee=0.0,
        total=total,
    )


def test_summary_with_no_orders_is_all_zeros():
    summary = build_summary([])
    assert summary.revenue == 0.0
    assert summary.delivered_orders == 0
    assert summary.orders_by_status["placed"] == 0


def test_revenue_only_counts_delivered_orders():
    orders = [
        make_order("O1", "delivered", total=31.99),
        make_order("O2", "placed", total=50.0),
    ]
    assert build_summary(orders).revenue == 31.99


def test_cancelled_orders_are_counted_but_not_in_revenue():
    orders = [
        make_order("O1", "cancelled", total=40.0),
        make_order("O2", "delivered", total=10.0),
    ]
    summary = build_summary(orders)
    assert summary.cancelled_orders == 1
    assert summary.revenue == 10.0


def test_summary_counts_every_status():
    orders = [
        make_order("O1", "placed"),
        make_order("O2", "placed"),
        make_order("O3", "ready"),
    ]
    counts = build_summary(orders).orders_by_status
    assert counts["placed"] == 2
    assert counts["ready"] == 1
    assert counts["delivered"] == 0
    

def test_summary_with_no_orders_is_all_zeros():
    summary = build_summary([])
    assert summary.revenue == 0.0
    assert summary.delivered_orders == 0
    assert summary.orders_by_status == {
        "placed": 0,
        "preparing": 0,
        "ready": 0,
        "out_for_delivery": 0,
        "delivered": 0,
        "cancelled": 0,
    }