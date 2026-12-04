from app.schemas.order import Order, OrderItem
from app.services.report_service import build_summary, build_top_items, build_restaurant_revenue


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

def test_top_items_with_no_orders_is_empty():
    assert build_top_items([]) == []


def test_top_items_adds_quantities_across_orders():
    orders = [
        make_order("O1", "delivered", items=[("M1", "Dragon Roll", 2)]),
        make_order("O2", "delivered", items=[("M1", "Dragon Roll", 3)]),
    ]
    top = build_top_items(orders)
    assert top[0].quantity_sold == 5


def test_top_items_ignores_orders_that_are_not_delivered():
    orders = [
        make_order("O1", "cancelled", items=[("M1", "Dragon Roll", 9)]),
        make_order("O2", "delivered", items=[("M2", "Miso Soup", 1)]),
    ]
    top = build_top_items(orders)
    assert [t.menu_item_id for t in top] == ["M2"]


def test_top_items_tie_is_sorted_by_name():
    orders = [
        make_order(
            "O1",
            "delivered",
            items=[("M2", "Miso Soup", 2), ("M1", "Dragon Roll", 2)],
        )
    ]
    top = build_top_items(orders)
    assert [t.name for t in top] == ["Dragon Roll", "Miso Soup"]

def test_restaurant_revenue_with_no_orders_is_empty():
    assert build_restaurant_revenue([]) == []


def test_restaurant_revenue_groups_by_restaurant():
    orders = [
        make_order("O1", "delivered", "A1", "Kelowna Sushi", total=20.0),
        make_order("O2", "delivered", "A1", "Kelowna Sushi", total=10.0),
        make_order("O3", "delivered", "A4", "Pizza Lair", total=50.0),
    ]
    rows = build_restaurant_revenue(orders)
    assert [r.restaurant_name for r in rows] == ["Pizza Lair", "Kelowna Sushi"]
    assert rows[1].delivered_orders == 2
    assert rows[1].revenue == 30.0


def test_restaurant_revenue_ignores_non_delivered_orders():
    orders = [
        make_order("O1", "cancelled", "A1", "Kelowna Sushi", total=40.0),
        make_order("O2", "placed", "A4", "Pizza Lair", total=25.0),
        make_order("O3", "delivered", "A1", "Kelowna Sushi", total=15.0),
    ]
    rows = build_restaurant_revenue(orders)
    assert len(rows) == 1
    assert rows[0].restaurant_id == "A1"
    assert rows[0].revenue == 15.0


def test_restaurant_revenue_tie_is_sorted_by_name():
    orders = [
        make_order("O1", "delivered", "A4", "Pizza Lair", total=20.0),
        make_order("O2", "delivered", "A1", "Kelowna Sushi", total=20.0),
    ]
    rows = build_restaurant_revenue(orders)
    assert [r.restaurant_name for r in rows] == ["Kelowna Sushi", "Pizza Lair"]
    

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
