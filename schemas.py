from datetime import date
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, Field


class MembershipPlanCreate(BaseModel):
    plan_name: str = Field(..., max_length=50)
    duration_months: int = Field(..., gt=0)
    price: Decimal = Field(..., gt=0)
    description: Optional[str] = None


class MembershipPlanUpdate(BaseModel):
    plan_name: Optional[str] = Field(None, max_length=50)
    duration_months: Optional[int] = Field(None, gt=0)
    price: Optional[Decimal] = Field(None, gt=0)
    description: Optional[str] = None


class MembershipPlanResponse(BaseModel):
    plan_id: int
    plan_name: str
    duration_months: int
    price: Decimal
    description: Optional[str] = None
