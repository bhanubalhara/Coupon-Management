"""
Seed data initialization for the coupon management system.
Includes demo user and sample coupons.
"""

from datetime import datetime, timedelta
from models import CouponCreate, DiscountType, Eligibility, UserContext
from storage import InMemoryStorage
from coupon_service import CouponService


def create_demo_user() -> UserContext:
    """Create the demo user as specified in requirements."""
    return UserContext(
        userId="demo-user-001",
        userTier="GOLD",
        country="IN",
        lifetimeSpend=15000.0,
        ordersPlaced=25,
    )


def seed_coupons(storage: InMemoryStorage, service: CouponService) -> None:
    """Seed the storage with sample coupons for testing."""
    
    now = datetime.now()
    
    # Sample coupon 1: Welcome coupon for new users
    welcome_coupon = CouponCreate(
        code="WELCOME100",
        description="Welcome discount for new customers",
        discountType=DiscountType.FLAT,
        discountValue=100.0,
        startDate=now - timedelta(days=30),
        endDate=now + timedelta(days=30),
        usageLimitPerUser=1,
        eligibility=Eligibility(
            allowedUserTiers=["NEW"],
            firstOrderOnly=True,
        ),
    )
    
    # Sample coupon 2: Percentage discount for regular users
    regular_coupon = CouponCreate(
        code="REGULAR10",
        description="10% off for regular customers",
        discountType=DiscountType.PERCENT,
        discountValue=10.0,
        maxDiscountAmount=500.0,
        startDate=now - timedelta(days=15),
        endDate=now + timedelta(days=45),
        usageLimitPerUser=3,
        eligibility=Eligibility(
            allowedUserTiers=["REGULAR", "GOLD"],
            minCartValue=1000.0,
        ),
    )
    
    # Sample coupon 3: Electronics category discount
    electronics_coupon = CouponCreate(
        code="ELECTRONICS15",
        description="15% off on electronics",
        discountType=DiscountType.PERCENT,
        discountValue=15.0,
        maxDiscountAmount=2000.0,
        startDate=now - timedelta(days=10),
        endDate=now + timedelta(days=20),
        eligibility=Eligibility(
            applicableCategories=["electronics"],
            minCartValue=2000.0,
        ),
    )
    
    # Sample coupon 4: High-value customer discount
    gold_coupon = CouponCreate(
        code="GOLD500",
        description="₹500 off for gold tier customers",
        discountType=DiscountType.FLAT,
        discountValue=500.0,
        startDate=now - timedelta(days=5),
        endDate=now + timedelta(days=60),
        eligibility=Eligibility(
            allowedUserTiers=["GOLD"],
            minLifetimeSpend=10000.0,
            minCartValue=2000.0,
        ),
    )
    
    # Sample coupon 5: Country-specific discount
    india_coupon = CouponCreate(
        code="INDIA20",
        description="20% off for Indian customers",
        discountType=DiscountType.PERCENT,
        discountValue=20.0,
        maxDiscountAmount=1000.0,
        startDate=now - timedelta(days=7),
        endDate=now + timedelta(days=30),
        eligibility=Eligibility(
            allowedCountries=["IN"],
            minCartValue=1500.0,
            minItemsCount=2,
        ),
    )
    
    # Sample coupon 6: Fashion category discount (expired for testing)
    expired_coupon = CouponCreate(
        code="FASHION50",
        description="₹50 off on fashion (expired)",
        discountType=DiscountType.FLAT,
        discountValue=50.0,
        startDate=now - timedelta(days=60),
        endDate=now - timedelta(days=30),  # Expired
        eligibility=Eligibility(
            applicableCategories=["fashion"],
        ),
    )
    
    # Create all coupons
    coupons = [
        welcome_coupon,
        regular_coupon,
        electronics_coupon,
        gold_coupon,
        india_coupon,
        expired_coupon,
    ]
    
    for coupon_data in coupons:
        try:
            service.create_coupon(coupon_data)
            print(f"✓ Seeded coupon: {coupon_data.code}")
        except ValueError as e:
            print(f"⚠ Skipped coupon {coupon_data.code}: {e}")


if __name__ == "__main__":
    # This can be run standalone to seed data
    storage = InMemoryStorage()
    service = CouponService(storage)
    seed_coupons(storage, service)
    print(f"\n✓ Seeded {len(service.get_all_coupons())} coupons")

