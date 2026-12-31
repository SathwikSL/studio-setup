
from datetime import date
from enum import Enum
from pydantic import BaseModel, Field


class Status(str, Enum):
    OPEN = "Open"
    IN_PROGRESS = "In Progress"
    CLOSED = "Closed"


class Ticket(BaseModel):
    ticket_id: int = Field(gt=0)
    customer_name: str = Field(min_length=2)
    service_type: str = Field(min_length=2)
    status: Status
    created_date: date
    description: str = Field(min_length=3)
