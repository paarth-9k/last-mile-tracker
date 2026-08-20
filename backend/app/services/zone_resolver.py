from sqlalchemy.orm import Session
from app.models import PincodeZoneMap

class ZoneResolver:
    @staticmethod
    def get_zone_id_for_pincode(db: Session, pincode: str) -> int:
        """
        Resolves a pincode to a specific administrative zone.
        """
        mapping = db.query(PincodeZoneMap).filter(PincodeZoneMap.pincode == pincode).first()
        if not mapping:
            raise ValueError(f"Service unserviceable: No zone mapped for pincode {pincode}")
        return mapping.zone_id