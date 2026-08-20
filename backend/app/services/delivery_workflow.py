from sqlalchemy.orm import Session
from app.models import Order, OrderStatus
from app.services.state_machine import OrderStateMachine
from app.services.assignment_engine import AssignmentEngine
from app.services.notification_service import NotificationService

class DeliveryWorkflow:
    @staticmethod
    def mark_delivery_failed(db: Session, order_id: int, agent_id: int, failure_reason: str):
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order or order.assigned_agent_id != agent_id:
            raise ValueError("Unauthorized or invalid order")

        # 1. State Machine transition to FAILED
        OrderStateMachine.transition_order(
            db=db,
            order_id=order.id,
            new_status=OrderStatus.FAILED,
            actor_id=agent_id,
            notes=f"Delivery failed: {failure_reason}"
        )
        
        # 2. Free up the agent by unassigning them so they can take other orders
        order.assigned_agent_id = None
        db.commit()

        # 3. Notify Customer
        NotificationService.notify_status_change(
            customer_email=order.customer.email,
            order_id=order.id,
            new_status=OrderStatus.FAILED.value,
            notes=f"Please log in to reschedule. Reason: {failure_reason}"
        )

    @staticmethod
    def reschedule_order(db: Session, order_id: int, customer_id: int, new_date_str: str):
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order or order.customer_id != customer_id:
            raise ValueError("Unauthorized or invalid order")

        current_status = OrderStateMachine.get_current_status(db, order_id)
        if current_status != OrderStatus.FAILED:
            raise ValueError("Only FAILED orders can be rescheduled")

        # 1. State Machine: Log the reschedule request
        OrderStateMachine.transition_order(
            db=db,
            order_id=order.id,
            new_status=OrderStatus.PENDING, # Resetting the lifecycle
            actor_id=customer_id,
            notes=f"Customer rescheduled for: {new_date_str}"
        )

        # 2. Attempt Auto-Reassignment
        try:
            AssignmentEngine.auto_assign_agent(db, order.id, order.pickup_pincode)
        except Exception as e:
            # If no agents are available right now, it safely stays PENDING
            pass 

        db.commit()
        
        # 3. Notify Customer
        NotificationService.notify_status_change(
            customer_email=order.customer.email,
            order_id=order.id,
            new_status="RESCHEDULED",
            notes=f"Your order is now queued for {new_date_str}."
        )