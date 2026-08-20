from app.models import AgentProfile, PincodeZoneMap, User
from app.email_service import send_status_email
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import OrderCreate, OrderResponse, OrderStatusUpdate
from app.models import User, Order, OrderStatus
from app.models import OrderStatusHistory, UserRole
from app.services.auth import get_current_user, get_current_agent
from app.services.rate_engine import RateEngine
from app.services.assignment_engine import AssignmentEngine
from app.services.state_machine import OrderStateMachine
from app.services.delivery_workflow import DeliveryWorkflow
from app.schemas import OrderStatusUpdate
from app.models import UserRole
from app.schemas import RescheduleRequest
from app.models import PincodeZoneMap

router = APIRouter(prefix="/api/orders", tags=["Orders"])

from app.email_service import send_status_email  # Make sure this is imported at the top

@router.post("/", response_model=OrderResponse)
def create_order(order_data: OrderCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    try:
        # 1. Run the pricing engine
        pricing = RateEngine.calculate_charge(
            db=db,
            pickup_pincode=order_data.pickup_pincode,
            drop_pincode=order_data.drop_pincode,
            length=order_data.length,
            breadth=order_data.breadth,
            height=order_data.height,
            actual_weight=order_data.actual_weight,
            order_type=order_data.order_type,
            payment_type=order_data.payment_type
        )

        # 2. Create the Order securely locking in the rate
        new_order = Order(
            customer_id=current_user.id,
            pickup_pincode=order_data.pickup_pincode,
            drop_pincode=order_data.drop_pincode,
            length=order_data.length,
            breadth=order_data.breadth,
            height=order_data.height,
            actual_weight=order_data.actual_weight,
            volumetric_weight=pricing["volumetric_weight"],
            billed_weight=pricing["billed_weight"],
            order_type=order_data.order_type,
            payment_type=order_data.payment_type,
            rate_card_id=pricing["rate_card_id"],
            calculated_charge=pricing["total_calculated_charge"],
            cod_surcharge_applied=pricing["cod_surcharge_applied"]
        )
        db.add(new_order)
        db.commit()
        db.refresh(new_order)

        # 3. Initialize State Machine (PENDING)
        OrderStateMachine.transition_order(db, new_order.id, OrderStatus.PENDING)

        # 4. The Autonomous Routing Engine
        print(f"\n[SYSTEM] Hunting for available Agent in Zone ID {pricing['pickup_zone_id']}...")
        
        # Query the database directly for an active agent in this exact zone
        from app.models import AgentProfile # Ensure this is imported at the top of your file
        
        available_agent = db.query(AgentProfile).filter(
            AgentProfile.current_zone_id == pricing["pickup_zone_id"],
            AgentProfile.is_available == True
        ).first()

        if available_agent:
            # Route the package
            new_order.assigned_agent_id = available_agent.user_id
            db.commit()
            db.refresh(new_order)
            print(f"[SYSTEM] ✅ SUCCESS: Consignment #{new_order.id} instantly routed to Agent ID {available_agent.user_id}!\n")
        else:
            print(f"[SYSTEM] ❌ FAILED: No active agents found in Zone {pricing['pickup_zone_id']}. Consignment remains unassigned.\n")

        
        # 5. Trigger Email Notification to the Customer
        customer = db.query(User).filter(User.id == new_order.customer_id).first()
        if customer:
            send_status_email(
                to_email=customer.email, 
                order_id=new_order.id, 
                new_status="PENDING (Order Created)",
                customer_name=f"User #{customer.id}"
            )

        return {
            "id": new_order.id,
            "status": OrderStateMachine.get_current_status(db, new_order.id),
            "calculated_charge": new_order.calculated_charge,
            "assigned_agent_id": new_order.assigned_agent_id
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.patch("/{order_id}/status")
def update_order_status(
    order_id: int, 
    payload: OrderStatusUpdate, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Consignment not found")
    
    # RBAC check for Agents
    if current_user.role == UserRole.AGENT and order.assigned_agent_id != current_user.id:
        raise HTTPException(status_code=403, detail="Unauthorized to modify this consignment")
        
    try:
        if current_user.role == UserRole.ADMIN:
            # ADMIN SUPERPOWER: Bypass State Machine rules and force the ledger update
            new_history = OrderStatusHistory(
                order_id=order.id,
                status=payload.new_status,
                actor_id=current_user.id,
                notes=payload.notes or "Admin Manual Override"
            )
            db.add(new_history)
            db.commit()
        else:
            # AGENT FLOW: Strictly enforce State Machine transitions
            OrderStateMachine.transition_order(db, order_id, payload.new_status)
        
        # Trigger Email Notification to the Customer
        customer = db.query(User).filter(User.id == order.customer_id).first()
        if customer:
            status_str = payload.new_status.value if hasattr(payload.new_status, 'value') else str(payload.new_status)
            send_status_email(
                to_email=customer.email, 
                order_id=order.id, 
                new_status=status_str,
                customer_name=f"User #{customer.id}"
            )
            
        return {"message": "Consignment state updated successfully", "status": payload.new_status}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/")
def get_orders(
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    # Filter based on RBAC
    if current_user.role == UserRole.ADMIN:
        orders = db.query(Order).all()
    elif current_user.role == UserRole.AGENT:
        orders = db.query(Order).filter(Order.assigned_agent_id == current_user.id).all()
    else:
        orders = db.query(Order).filter(Order.customer_id == current_user.id).all()
        
    # Format the data so the frontend receives the latest status from the ledger
    response = []
    for order in orders:
        # Fetch the most recent status from the history ledger
        latest_status = db.query(OrderStatusHistory).filter(
            OrderStatusHistory.order_id == order.id
        ).order_by(OrderStatusHistory.timestamp.desc()).first()
        
        status_val = latest_status.status if latest_status else "PENDING"
        
        response.append({
            "id": order.id,
            "pickup_pincode": order.pickup_pincode,
            "drop_pincode": order.drop_pincode,
            "type": order.order_type,
            "billed_weight": order.billed_weight,
            "calculated_charge": order.calculated_charge,
            "status": status_val
        })
        
    return response



@router.post("/{order_id}/reschedule")
def reschedule_order(
    order_id: int, 
    payload: RescheduleRequest, 
    db: Session = Depends(get_db), 
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Consignment not found")
        
    # Ensure only the customer who owns the package can reschedule it
    if current_user.role == UserRole.CUSTOMER and order.customer_id != current_user.id:
        raise HTTPException(status_code=403, detail="Unauthorized")

    # 1. Add new PENDING status to the history ledger with the reschedule date
    new_history = OrderStatusHistory(
        order_id=order.id,
        status="PENDING",
        actor_id=current_user.id,
        notes=f"Customer rescheduled delivery for: {payload.new_date_str}"
    )
    db.add(new_history)
    
    # 2. Clear the old agent so the system can find a new one
    order.assigned_agent_id = None
    db.commit()

    # 3. Re-trigger Auto-Assignment for the new attempt
    pincode_mapping = db.query(PincodeZoneMap).filter(PincodeZoneMap.pincode == order.pickup_pincode).first()
    if pincode_mapping:
        # Assuming AssignmentEngine.auto_assign_agent exists as used in create_order
        AssignmentEngine.auto_assign_agent(db, order.id, pincode_mapping.zone_id)
        
    # 4. Send Confirmation Email
    customer = db.query(User).filter(User.id == order.customer_id).first()
    if customer:
        send_status_email(
            to_email=customer.email, 
            order_id=order.id, 
            new_status=f"RESCHEDULED (New Date: {payload.new_date_str})",
            customer_name=f"User #{customer.id}"
        )

    return {"message": f"Successfully rescheduled for {payload.new_date_str}"}