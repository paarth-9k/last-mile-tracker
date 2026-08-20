import math
from sqlalchemy.orm import Session
from app.models import RateCard, OrderType, PaymentType
from app.services.zone_resolver import ZoneResolver

class RateEngine:
    @staticmethod
    def calculate_charge(
        db: Session, 
        pickup_pincode: str, 
        drop_pincode: str,
        length: float, 
        breadth: float, 
        height: float, 
        actual_weight: float,
        order_type: OrderType, 
        payment_type: PaymentType
    ) -> dict:
        
        # 1. Resolve geographic zones
        from_zone_id = ZoneResolver.get_zone_id_for_pincode(db, pickup_pincode)
        to_zone_id = ZoneResolver.get_zone_id_for_pincode(db, drop_pincode)

        # 2. Calculate Volumetric vs Actual Weight
        volumetric_weight = (length * breadth * height) / 5000.0
        billed_weight = max(actual_weight, volumetric_weight)

        # 3. Securely Fetch the Active Versioned Rate Card
        # `valid_to.is_(None)` is the magic that ensures past orders aren't affected by new rates
        rate_card = db.query(RateCard).filter(
            RateCard.from_zone_id == from_zone_id,
            RateCard.to_zone_id == to_zone_id,
            RateCard.order_type == order_type,
            RateCard.valid_to.is_(None) 
        ).first()

        if not rate_card:
            raise ValueError(
                f"No active rate card found for route Zone {from_zone_id} -> Zone {to_zone_id} ({order_type.value})"
            )

        # 4. Freight Math
        # Base rate covers the first 1kg. 
        # Extra rate applies per additional kg or part thereof (math.ceil)
        extra_kgs = max(0.0, math.ceil(billed_weight) - 1.0)
        freight_charge = rate_card.base_rate + (extra_kgs * rate_card.extra_weight_rate)

        # 5. COD Surcharge Evaluation
        cod_surcharge = rate_card.cod_surcharge if payment_type == PaymentType.COD else 0.0
        
        total_charge = freight_charge + cod_surcharge

        return {
            "pickup_zone_id": from_zone_id,
            "drop_zone_id": to_zone_id,
            "volumetric_weight": round(volumetric_weight, 3),
            "billed_weight": round(billed_weight, 3),
            "rate_card_id": rate_card.id,
            "freight_charge": round(freight_charge, 2),
            "cod_surcharge_applied": round(cod_surcharge, 2),
            "total_calculated_charge": round(total_charge, 2)
        }