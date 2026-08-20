import math
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models import Base, User, UserRole, Zone, PincodeZoneMap, AgentProfile, RateCard, OrderType
from app.services.auth import get_password_hash

def seed_data():
    db: Session = SessionLocal()
    
    print("Checking if database is already seeded...")
    if db.query(User).count() > 0:
        print("Database already contains data. Skipping seed to prevent duplicates.")
        db.close()
        return

    print("Seeding Zones...")
    north_zone = Zone(name="North Zone (Delhi NCR)")
    south_zone = Zone(name="South Zone (Chennai)")
    west_zone = Zone(name="West Zone (Mumbai)")
    db.add_all([north_zone, south_zone, west_zone])
    db.commit()

    print("Seeding Pincodes...")
    pincodes = [
        PincodeZoneMap(pincode="110001", zone_id=north_zone.id), # New Delhi
        PincodeZoneMap(pincode="122018", zone_id=north_zone.id), # Gurugram
        PincodeZoneMap(pincode="600001", zone_id=south_zone.id), # Chennai
        PincodeZoneMap(pincode="600127", zone_id=south_zone.id), # Melakottaiyur
        PincodeZoneMap(pincode="400001", zone_id=west_zone.id),  # Mumbai
    ]
    db.add_all(pincodes)
    db.commit()

    print("Seeding Users...")
    admin = User(email="admin@unthinkable.com", hashed_password=get_password_hash("admin123"), role=UserRole.ADMIN)
    customer = User(email="customer@test.com", hashed_password=get_password_hash("cust123"), role=UserRole.CUSTOMER)
    agent1 = User(email="agent.north@test.com", hashed_password=get_password_hash("agent123"), role=UserRole.AGENT)
    agent2 = User(email="agent.south@test.com", hashed_password=get_password_hash("agent123"), role=UserRole.AGENT)
    
    db.add_all([admin, customer, agent1, agent2])
    db.commit()

    print("Seeding Agent Profiles...")
    db.add(AgentProfile(user_id=agent1.id, current_zone_id=north_zone.id, is_available=True))
    db.add(AgentProfile(user_id=agent2.id, current_zone_id=south_zone.id, is_available=True))
    db.commit()

    print("Seeding Versioned Rate Cards...")
    # B2C: North to South
    rc1 = RateCard(
        order_type=OrderType.B2C, from_zone_id=north_zone.id, to_zone_id=south_zone.id,
        base_rate=150.0, extra_weight_rate=80.0, cod_surcharge=50.0
    )
    # B2B: North to South (Cheaper bulk rates)
    rc2 = RateCard(
        order_type=OrderType.B2B, from_zone_id=north_zone.id, to_zone_id=south_zone.id,
        base_rate=100.0, extra_weight_rate=45.0, cod_surcharge=0.0
    )
    # Intra-zone B2C: South to South
    rc3 = RateCard(
        order_type=OrderType.B2C, from_zone_id=south_zone.id, to_zone_id=south_zone.id,
        base_rate=60.0, extra_weight_rate=30.0, cod_surcharge=30.0
    )
    db.add_all([rc1, rc2, rc3])
    db.commit()

    print("Database seeding completed successfully!")
    print("------------------------------------------------")
    print("Test Accounts:")
    print("Admin: admin@unthinkable.com / admin123")
    print("Customer: customer@test.com / cust123")
    print("Agent (North): agent.north@test.com / agent123")
    print("------------------------------------------------")
    db.close()

if __name__ == "__main__":
    seed_data()