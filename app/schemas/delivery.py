from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

DeliveryStatus = Literal["pending", "assigned", "in_progress", "completed"]

class Driver(BaseModel):
    """Represents a driver and their availability."""
    id: str = Field(min_length=1)
    name: str = Field(min_length=1, max_length=80)
    is_available: bool

class Delivery(BaseModel):
    """Represents a delivery associated with an order."""
    id: str = Field(min_length=1)
    order_id: str = Field(min_length=1)
    driver_id: str | None = None # None until a driver is assigned
    status: DeliveryStatus

class DeliveryCreate(BaseModel):
    """Request body for creating a delivery."""
    model_config = ConfigDict(extra="forbid")

    order_id: str = Field(min_length=1)

class AssignRequest(BaseModel):
    """Request body for assigning a driver to a delivery."""
    model_config = ConfigDict(extra="forbid")

    driver_id: str = Field(min_length=1)