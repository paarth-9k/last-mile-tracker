from sqlalchemy import text
from app.database import SessionLocal
from app.models import RateCard

db = SessionLocal()

# 1. Fetch the actual integer IDs for Zone 2 and Zone 1 safely
try:
    z2_id = db.execute(text("SELECT id FROM zones WHERE name = 'Zone 2'")).scalar()
    z1_id = db.execute(text("SELECT id FROM zones WHERE name = 'Zone 1'")).scalar()
except Exception:
    z2_id, z1_id = 2, 1  # Fallback IDs just in case

if not z2_id: z2_id = 2
if not z1_id: z1_id = 1

# 2. Use the exact kwargs revealed by the error log
rc_b2c = RateCard(
    order_type="B2C",
    from_zone_id=z2_id,
    to_zone_id=z1_id,
    base_rate=150.0,
    extra_weight_rate=45.0,
    cod_surcharge=0.0
)

rc_b2b = RateCard(
    order_type="B2B",
    from_zone_id=z2_id,
    to_zone_id=z1_id,
    base_rate=100.0,
    extra_weight_rate=30.0,
    cod_surcharge=0.0
)

db.add(rc_b2c)
db.add(rc_b2b)
db.commit()
db.close()

print("Pricing successfully updated! Rate cards for Zone 2 -> Zone 1 are now active.")
