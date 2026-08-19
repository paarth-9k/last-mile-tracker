import enum
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Enum, Boolean
from sqlalchemy.orm import relationship
from app.database import Base

class UserRole(str, enum.Enum):
    ADMIN = "ADMIN"
    CUSTOMER = "CUSTOMER"
    AGENT = "AGENT"

class OrderType(str, enum.Enum):
    B2B = "B2B"
    B2C = "B2C"

class PaymentType(str, enum.Enum):
    PREPAID = "PREPAID"
    COD = "COD"

class OrderStatus(str, enum.Enum):
    PENDING = "PENDING"
    ASSIGNED = "ASSIGNED"
    PICKED_UP = "PICKED_UP"
    IN_TRANSIT = "IN_TRANSIT"
    OUT_FOR_DELIVERY = "OUT_FOR_DELIVERY"
    DELIVERED = "DELIVERED"
    FAILED = "FAILED"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), nullable=False)
    is_active = Column(Boolean, default=True)

    agent_profile = relationship("AgentProfile", back_populates="user", uselist=False)
    orders = relationship("Order", back_populates="customer", foreign_keys="Order.customer_id")

class Zone(Base):
    __tablename__ = "zones"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)

class PincodeZoneMap(Base):
    __tablename__ = "pincode_zone_map"
    pincode = Column(String, primary_key=True, index=True)
    zone_id = Column(Integer, ForeignKey("zones.id"), nullable=False)
    zone = relationship("Zone")

class AgentProfile(Base):
    __tablename__ = "agent_profiles"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    current_zone_id = Column(Integer, ForeignKey("zones.id"), nullable=True)
    is_available = Column(Boolean, default=True)
    last_assigned_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="agent_profile")
    current_zone = relationship("Zone")

class RateCard(Base):
    __tablename__ = "rate_cards"
    id = Column(Integer, primary_key=True, index=True)
    order_type = Column(Enum(OrderType), nullable=False)
    from_zone_id = Column(Integer, ForeignKey("zones.id"), nullable=False)
    to_zone_id = Column(Integer, ForeignKey("zones.id"), nullable=False)
    base_rate = Column(Float, nullable=False) # rate up to 1kg
    extra_weight_rate = Column(Float, nullable=False) # rate per extra kg
    cod_surcharge = Column(Float, default=0.0)
    
    # Versioning
    valid_from = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    valid_to = Column(DateTime(timezone=True), nullable=True)

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    pickup_pincode = Column(String, ForeignKey("pincode_zone_map.pincode"), nullable=False)
    drop_pincode = Column(String, ForeignKey("pincode_zone_map.pincode"), nullable=False)
    
    # Dimensions & Weight Logic
    length = Column(Float, nullable=False)
    breadth = Column(Float, nullable=False)
    height = Column(Float, nullable=False)
    actual_weight = Column(Float, nullable=False)
    volumetric_weight = Column(Float, nullable=False)
    billed_weight = Column(Float, nullable=False)
    
    order_type = Column(Enum(OrderType), nullable=False)
    payment_type = Column(Enum(PaymentType), nullable=False)
    
    # Immutable Pricing Snapshots
    rate_card_id = Column(Integer, ForeignKey("rate_cards.id"), nullable=False)
    calculated_charge = Column(Float, nullable=False)
    cod_surcharge_applied = Column(Float, default=0.0)

    # Assignment
    assigned_agent_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    customer = relationship("User", foreign_keys=[customer_id], back_populates="orders")
    agent = relationship("User", foreign_keys=[assigned_agent_id])
    rate_card = relationship("RateCard")
    status_history = relationship("OrderStatusHistory", back_populates="order", order_by="OrderStatusHistory.timestamp")

class OrderStatusHistory(Base):
    __tablename__ = "order_status_history"
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    status = Column(Enum(OrderStatus), nullable=False)
    actor_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    notes = Column(String, nullable=True)

    order = relationship("Order", back_populates="status_history")