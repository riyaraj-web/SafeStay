"""Seed database with synthetic data

⚠️ ALL DATA GENERATED HERE IS SYNTHETIC AND FOR DEMONSTRATION ONLY.
DO NOT USE FOR ACTUAL RENTAL DECISIONS.
"""
import asyncio
import random
from faker import Faker
from sqlalchemy import select

from app.core.config import settings
from app.core.database import AsyncSessionLocal
from app.models import Listing, Review, AreaSafety, User, UserRole
from app.core.security import hash_password
from app.services.embedding_service import get_embedding

fake = Faker('en_IN')

# Noida/NCR sectors
SECTORS = [
    "Sector 62", "Sector 63", "Sector 56", "Sector 16", "Sector 18", "Sector 52",
    "Sector 58", "Sector 15", "Sector 27", "Sector 22", "Sector 51",
    "Sector 76", "Sector 78", "Sector 121", "Sector 128", "Sector 137",
    "Greater Noida", "Noida Extension", "Sector 135", "Sector 142", "Sector 144"
]

AMENITIES = [
    "wifi", "ac", "parking", "laundry", "food", "gym", "tv", "geyser",
    "fridge", "washing_machine", "microwave", "study_table", "cupboard",
    "power_backup", "water_filter", "housekeeping"
]

ROOM_TYPES = ["single", "double", "triple", "shared"]
GENDER_PREFS = ["male", "female", "any"]

# Sector coordinates (approximate)
SECTOR_COORDS = {
    "Sector 62": (28.6262, 77.3635),
    "Sector 63": (28.6287, 77.3794),
    "Sector 56": (28.5965, 77.3620),
    "Sector 16": (28.5706, 77.3272),
    "Sector 18": (28.5706, 77.3272),
    "Sector 52": (28.5833, 77.3667),
    "Sector 58": (28.6076, 77.3625),
    "Sector 15": (28.5850, 77.3133),
    "Sector 27": (28.5742, 77.3358),
    "Sector 22": (28.5817, 77.3350),
    "Sector 51": (28.5850, 77.3608),
    "Sector 76": (28.5708, 77.3658),
    "Sector 78": (28.5667, 77.3783),
    "Sector 121": (28.5133, 77.3933),
    "Sector 128": (28.5333, 77.3850),
    "Sector 137": (28.5000, 77.3967),
    "Greater Noida": (28.4744, 77.5040),
    "Noida Extension": (28.6250, 77.4333),
    "Sector 135": (28.4967, 77.3900),
    "Sector 142": (28.4883, 77.4033),
    "Sector 144": (28.4850, 77.4067),
}


async def create_test_users(db):
    """Create or refresh seeded demo users so their documented credentials work."""
    print("Creating test users...")

    demo_users = [
        ("admin@safestay.com", "admin123", "Admin User", UserRole.ADMIN),
        *[(f"user{i+1}@example.com", "password123", fake.name(), UserRole.USER) for i in range(5)],
    ]
    for email, password, name, role in demo_users:
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        if user is None:
            user = User(email=email, full_name=name)
            db.add(user)
        user.password_hash = hash_password(password)
        user.full_name = name
        user.role = role
        user.is_active = True
    
    await db.commit()
    print("Ensured 6 demo users (1 admin, 5 regular)")


async def create_area_safety(db):
    """Create area safety data"""
    print("Creating area safety data...")
    
    for sector in SECTORS:
        result = await db.execute(select(AreaSafety).where(AreaSafety.sector == sector))
        area_safety = result.scalar_one_or_none()

        # Generate synthetic safety metrics
        base_score = random.uniform(40, 90)
        
        if area_safety is None:
            area_safety = AreaSafety(sector=sector)
            db.add(area_safety)

        area_safety.area = "Noida" if "Greater" not in sector else "Greater Noida"
        area_safety.safety_score = base_score
        area_safety.police_station_distance_km = random.uniform(0.5, 5.0)
        area_safety.hospital_distance_km = random.uniform(0.3, 4.0)
        area_safety.main_road_access = random.choice([True, True, False])
        area_safety.street_lighting_quality = random.randint(2, 5)
        area_safety.public_transport_access = random.randint(2, 5)
        area_safety.crime_rate = random.choice(["low", "low", "medium", "high"])
        area_safety.data = {"last_crime_incident": fake.date_this_year().isoformat()}
    
    await db.commit()
    print(f"Created {len(SECTORS)} area safety records")


async def create_listings(db):
    """Create synthetic listings"""
    print("Creating listings...")
    
    listings = []
    
    for i in range(220):  # 220 listings
        sector = random.choice(SECTORS)
        coords = SECTOR_COORDS.get(sector, (28.6262, 77.3635))
        
        # Add small random offset to coordinates
        lat = coords[0] + random.uniform(-0.01, 0.01)
        lon = coords[1] + random.uniform(-0.01, 0.01)
        
        room_type = random.choice(ROOM_TYPES)
        gender = random.choice(GENDER_PREFS)
        
        # Price based on room type and sector
        base_price = 8000 if "Greater" in sector else 10000
        if room_type == "single":
            price = base_price + random.randint(2000, 6000)
        elif room_type == "double":
            price = base_price + random.randint(1000, 4000)
        elif room_type == "triple":
            price = base_price + random.randint(500, 3000)
        else:  # shared
            price = base_price + random.randint(0, 2000)
        
        # Random amenities (3-8 amenities)
        num_amenities = random.randint(3, 8)
        amenities_list = random.sample(AMENITIES, num_amenities)
        
        # Safety features (random but weighted)
        has_cctv = random.random() < 0.6
        has_security = random.random() < 0.5
        on_main_road = random.random() < 0.7
        near_police = random.random() < 0.3
        
        # Generate listing text
        title = f"{room_type.title()} Room PG in {sector}"
        if gender != "any":
            title += f" for {gender.title()}"
        
        description_templates = [
            f"Comfortable {room_type} room available in {sector}. Well-maintained property with modern facilities. {'CCTV surveillance ' if has_cctv else ''}{'24/7 security ' if has_security else ''}Close to metro and markets.",
            f"Affordable {room_type} accommodation in {sector}. Peaceful environment, good connectivity. {'Security guard on duty.' if has_security else ''}Perfect for working professionals.",
            f"Spacious {room_type} room in {sector}. {'Located on main road ' if on_main_road else ''}with easy access to public transport. Safe neighborhood with all basic amenities.",
            f"Looking for roommates for {room_type} sharing in {sector}. {'CCTV equipped ' if has_cctv else ''}Clean and hygienic surroundings. Ideal for students and professionals.",
        ]
        
        description = random.choice(description_templates)
        
        listing = Listing(
            title=title,
            description=description,
            sector=sector,
            area="Noida" if "Greater" not in sector else "Greater Noida",
            address=f"{fake.street_address()}, {sector}, Noida",
            latitude=lat,
            longitude=lon,
            price=price,
            gender_preference=gender,
            room_type=room_type,
            amenities=amenities_list,
            has_cctv=has_cctv,
            has_security_guard=has_security,
            on_main_road=on_main_road,
            near_police_station=near_police,
            landlord_name=fake.name() if random.random() < 0.8 else None,
            landlord_phone=fake.phone_number() if random.random() < 0.8 else None,
            is_active=True
        )
        
        db.add(listing)
        listings.append(listing)
        
        if (i + 1) % 50 == 0:
            print(f"  Created {i + 1} listings...")
    
    await db.commit()
    print(f"Created {len(listings)} listings")
    
    # Generate embeddings
    print("Generating embeddings for semantic search...")
    for i, listing in enumerate(listings):
        # Refresh to get IDs
        await db.refresh(listing)
        
        # Generate embedding from title + description
        text = f"{listing.title}. {listing.description}"
        embedding = await get_embedding(text)
        listing.embedding = embedding
        
        if (i + 1) % 50 == 0:
            print(f"  Generated embeddings for {i + 1} listings...")
    
    await db.commit()
    print("Embeddings generated")
    
    return listings


async def create_reviews(db, listings):
    """Create synthetic reviews"""
    print("Creating reviews...")
    
    review_templates = [
        "Good place, owner is cooperative. {safety}",
        "Stayed here for 6 months. Clean and well-maintained. {safety}",
        "Decent PG, no major issues. {safety}",
        "Value for money. Would recommend. {safety}",
        "Could be better maintained but overall okay. {safety}",
        "Great experience, felt safe and comfortable. {safety}",
        "Average property, rent is slightly high. {safety}",
    ]
    
    safety_comments = [
        "Area is quite safe, good street lighting.",
        "CCTV works well, security guard is alert.",
        "Felt safe even during late night hours.",
        "On main road, well-connected.",
        "Peaceful locality, no safety concerns.",
    ]
    
    total_reviews = 0
    
    for listing in listings:
        # Each listing gets 0-5 reviews
        num_reviews = random.choices([0, 1, 2, 3, 4, 5], weights=[10, 15, 25, 25, 15, 10])[0]
        
        for _ in range(num_reviews):
            rating = random.choices([1, 2, 3, 4, 5], weights=[2, 5, 20, 40, 33])[0]
            safety_rating = random.choices([1, 2, 3, 4, 5], weights=[2, 5, 15, 35, 43])[0]
            cleanliness = random.choices([1, 2, 3, 4, 5], weights=[3, 7, 25, 35, 30])[0]
            landlord = random.choices([1, 2, 3, 4, 5], weights=[5, 10, 25, 30, 30])[0]
            
            template = random.choice(review_templates)
            safety_comment = random.choice(safety_comments) if listing.has_cctv or listing.has_security_guard else "Adequate safety measures."
            text = template.format(safety=safety_comment)
            
            review = Review(
                listing_id=listing.id,
                rating=rating,
                text=text,
                safety_rating=safety_rating,
                cleanliness_rating=cleanliness,
                landlord_rating=landlord,
                is_verified=random.random() < 0.6,
                is_suspicious=random.random() < 0.05  # 5% suspicious
            )
            db.add(review)
            total_reviews += 1
    
    await db.commit()
    print(f"Created {total_reviews} reviews")


async def main():
    """Main seed function"""
    print("=" * 50)
    print("🌱 SEEDING DATABASE WITH SYNTHETIC DATA")
    print("⚠️  ALL DATA IS SYNTHETIC - FOR DEMO ONLY")
    print("=" * 50)
    
    async with AsyncSessionLocal() as db:
        # Check if data already exists
        result = await db.execute(select(Listing).limit(1))
        if result.scalar_one_or_none():
            print("\\n⚠️  Database already contains listings. Clear first? (y/n)")
            # For automation, we'll proceed anyway
            print("Proceeding with seed...")
        
        if settings.environment == "production":
            print("Skipping seeded demo accounts in production")
        else:
            await create_test_users(db)
        await create_area_safety(db)
        listings = await create_listings(db)
        await create_reviews(db, listings)
    
    print("\\n" + "=" * 50)
    print("✅ DATABASE SEEDING COMPLETE")
    print("=" * 50)
    if settings.environment != "production":
        print("\\nTest credentials:")
        print("  Admin: admin@safestay.com / admin123")
        print("  User:  user1@example.com / password123")
    print("\\n⚠️  Remember: All data is SYNTHETIC!")


if __name__ == "__main__":
    asyncio.run(main())
