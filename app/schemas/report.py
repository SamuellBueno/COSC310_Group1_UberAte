from pydantic import BaseModel


class SalesSummary(BaseModel):
    """Platform-wide order counts by status and revenue from delivered orders."""
    delivered_orders: int
    cancelled_orders: int
    revenue: float
    orders_by_status: dict[str, int]

class TopItem(BaseModel):
    menu_item_id: str
    name: str
    quantity_sold: int

class RestaurantRevenue(BaseModel):
    restaurant_id: str
    restaurant_name: str
    delivered_orders: int
    revenue: float
