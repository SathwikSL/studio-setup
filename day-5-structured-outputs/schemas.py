
from typing import Literal, Optional
from pydantic import BaseModel, Field, ConfigDict


class ComplaintOutput(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    equipment: str = Field(
        ...,
        min_length=1,
        description="Name of the equipment involved"
    )

    urgency: Literal["Low", "Medium", "High"] = Field(
        ...,
        description="Urgency level of the complaint"
    )

    hospital: Optional[str] = Field(
        default=None,
        description="Hospital name, or null if not mentioned"
    )

    next_action: str = Field(
        ...,
        min_length=1,
        description="Recommended action to resolve the complaint"
    )
