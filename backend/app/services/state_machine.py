from sqlalchemy.orm import Session
from app.models import Order, OrderStatus, OrderStatusHistory

class OrderStateMachine:
    # Define strict legal transitions
    VALID_TRANSITIONS = {
        OrderStatus.PENDING: [OrderStatus.ASSIGNED],
        OrderStatus.ASSIGNED: [OrderStatus.PICKED_UP],
        OrderStatus.PICKED_UP: [OrderStatus.IN_TRANSIT],
        OrderStatus.IN_TRANSIT: [OrderStatus.OUT_FOR_DELIVERY],
        OrderStatus.OUT_FOR_DELIVERY: [OrderStatus.DELIVERED, OrderStatus.FAILED],
        # On Failed, it goes back to Assigned for a new agent to retry
        OrderStatus.FAILED: [OrderStatus.ASSIGNED], 
        OrderStatus.DELIVERED: [] # Terminal state
    }

    @staticmethod
    def get_current_status(db: Session, order_id: int) -> OrderStatus:
        latest = db.query(OrderStatusHistory).filter(
            OrderStatusHistory.order_id == order_id
        ).order_by(OrderStatusHistory.timestamp.desc()).first()
        
        return latest.status if latest else OrderStatus.PENDING

    @staticmethod
    def transition_order(db: Session, order_id: int, new_status: OrderStatus, actor_id: int = None, notes: str = None):
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            raise ValueError("Order not found")

        current_status = OrderStateMachine.get_current_status(db, order_id)
        
        # Allow PENDING as an initial state without history
        if current_status != OrderStatus.PENDING and new_status not in OrderStateMachine.VALID_TRANSITIONS.get(current_status, []):
            raise ValueError(f"Invalid state transition from {current_status} to {new_status}")

        # Append to the immutable log
        history_entry = OrderStatusHistory(
            order_id=order.id,
            status=new_status,
            actor_id=actor_id,
            notes=notes
        )
        db.add(history_entry)
        db.commit()
        db.refresh(history_entry)
        
        return history_entry