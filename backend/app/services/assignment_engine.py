from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models import Order, AgentProfile, OrderStatus
from app.services.state_machine import OrderStateMachine

class AssignmentEngine:
    @staticmethod
    def auto_assign_agent(db: Session, order_id: int, pickup_zone_id: int) -> int:
        """
        Finds the best agent in the zone using Round-Robin (oldest assigned first).
        Uses row-locking to prevent concurrent double-booking.
        """
        order = db.query(Order).filter(Order.id == order_id).first()
        if not order:
            raise ValueError("Order not found")

        # SELECT ... FOR UPDATE SKIP LOCKED
        best_agent = db.query(AgentProfile).filter(
            AgentProfile.current_zone_id == pickup_zone_id,
            AgentProfile.is_available == True
        ).order_by(
            AgentProfile.last_assigned_at.asc().nulls_first() # Fairness algorithm
        ).with_for_update(skip_locked=True).first()

        if not best_agent:
            return None # No agents available in this zone right now

        # Assign the agent
        best_agent.last_assigned_at = datetime.now(timezone.utc)
        order.assigned_agent_id = best_agent.user_id
        
        # Trigger State Transition
        OrderStateMachine.transition_order(
            db=db, 
            order_id=order.id, 
            new_status=OrderStatus.ASSIGNED, 
            actor_id=None, # System assigned, no specific admin actor
            notes=f"System auto-assigned to Agent ID {best_agent.user_id}"
        )
        
        db.commit()
        return best_agent.user_id