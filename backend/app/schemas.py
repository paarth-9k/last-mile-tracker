from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from app.models import UserRole, OrderType, PaymentType, OrderStatus

class Token(BaseModel):
    access_token: str
    token_type: str

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: UserRole

class OrderCreate(BaseModel):
    pickup_pincode: str
    drop_pincode: str
    length: float
    breadth: float
    height: float
    actual_weight: float
    order_type: OrderType
    payment_type: PaymentType
    
class OrderStatusUpdate(BaseModel):
    new_status: OrderStatus
    notes: Optional[str] = None

class RescheduleRequest(BaseModel):
    new_date_str: str

class OrderResponse(BaseModel):
    id: int
    status: OrderStatus
    calculated_charge: float
    assigned_agent_id: Optional[int]

    model_config = {"from_attributes": True}