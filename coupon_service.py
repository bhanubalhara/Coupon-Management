"""
Coupon Service - Business logic for coupon management and evaluation.
"""

from datetime import datetime
from typing import Optional, List, Dict
from models import CouponCreate, CouponResponse, UserContext, Cart, DiscountType
from storage import Storage


class CouponService:
    """Service class for managing coupons and finding the best match."""
    
    def __init__(self, storage: Storage):
        """Initialize the service with a storage backend."""
        self.storage = storage
    
    def create_coupon(self, coupon_data: CouponCreate) -> CouponResponse:
        """
        Create a new coupon.
        
        Raises ValueError if coupon code already exists.
        """
        # Check if coupon code already exists
        existing = self.storage.get_coupon(coupon_data.code)
        if existing:
            raise ValueError(f"Coupon with code '{coupon_data.code}' already exists")
        
        # Create coupon response
        coupon = CouponResponse(**coupon_data.model_dump())
        
        # Store coupon
        self.storage.save_coupon(coupon)
        
        return coupon
    
    def get_coupon(self, code: str) -> Optional[CouponResponse]:
        """Get a coupon by its code."""
        return self.storage.get_coupon(code)
    
    def get_all_coupons(self) -> List[CouponResponse]:
        """Get all stored coupons."""
        return self.storage.get_all_coupons()
    
    def find_best_coupon(
        self,
        user_context: UserContext,
        cart: Cart,
        is_first_order: Optional[bool] = None,
    ) -> Optional[Dict]:
        """
        Find the best matching coupon for a user and cart.
        
        Returns a dictionary with:
        - coupon: CouponResponse object
        - discount_amount: float
        - final_cart_value: float
        
        Returns None if no eligible coupon is found.
        """
        # Determine if this is first order
        if is_first_order is None:
            is_first_order = user_context.ordersPlaced == 0
        
        # Get all coupons
        all_coupons = self.storage.get_all_coupons()
        
        # Filter eligible coupons
        eligible_coupons = []
        for coupon in all_coupons:
            if self._is_coupon_eligible(coupon, user_context, cart, is_first_order):
                discount_amount = self._calculate_discount(coupon, cart.cartValue)
                eligible_coupons.append({
                    "coupon": coupon,
                    "discount_amount": discount_amount,
                })
        
        if not eligible_coupons:
            return None
        
        # Select best coupon based on:
        # 1. Highest discount amount
        # 2. If tied, earliest endDate
        # 3. If still tied, lexicographically smaller code
        best = max(
            eligible_coupons,
            key=lambda x: (
                x["discount_amount"],
                -x["coupon"].endDate.timestamp(),  # Negative for earliest date
                x["coupon"].code,  # Lexicographically smaller
            ),
        )
        
        final_cart_value = max(0, cart.cartValue - best["discount_amount"])
        
        return {
            "coupon": best["coupon"],
            "discount_amount": best["discount_amount"],
            "final_cart_value": final_cart_value,
        }
    
    def _is_coupon_eligible(
        self,
        coupon: CouponResponse,
        user_context: UserContext,
        cart: Cart,
        is_first_order: bool,
    ) -> bool:
        """
        Check if a coupon is eligible for the given user and cart.
        
        Returns True if all eligibility criteria are met.
        """
        now = datetime.now()
        
        # Check date validity
        if not (coupon.startDate <= now <= coupon.endDate):
            return False
        
        # Check usage limit (simplified - in real system, would check actual usage history)
        # For this assignment, we'll assume we don't have usage tracking,
        # so we skip this check unless explicitly needed
        
        # Check user-based eligibility
        eligibility = coupon.eligibility
        
        # Check user tier
        if eligibility.allowedUserTiers:
            if user_context.userTier not in eligibility.allowedUserTiers:
                return False
        
        # Check lifetime spend
        if eligibility.minLifetimeSpend is not None:
            if user_context.lifetimeSpend < eligibility.minLifetimeSpend:
                return False
        
        # Check orders placed
        if eligibility.minOrdersPlaced is not None:
            if user_context.ordersPlaced < eligibility.minOrdersPlaced:
                return False
        
        # Check first order only
        if eligibility.firstOrderOnly is not None and eligibility.firstOrderOnly:
            if not is_first_order:
                return False
        
        # Check allowed countries
        if eligibility.allowedCountries:
            if user_context.country not in eligibility.allowedCountries:
                return False
        
        # Check cart-based eligibility
        # Check minimum cart value
        if eligibility.minCartValue is not None:
            if cart.cartValue < eligibility.minCartValue:
                return False
        
        # Check applicable categories
        if eligibility.applicableCategories:
            cart_categories = cart.get_categories()
            if not any(cat in eligibility.applicableCategories for cat in cart_categories):
                return False
        
        # Check excluded categories
        if eligibility.excludedCategories:
            cart_categories = cart.get_categories()
            if any(cat in eligibility.excludedCategories for cat in cart_categories):
                return False
        
        # Check minimum items count
        if eligibility.minItemsCount is not None:
            if cart.totalItemsCount < eligibility.minItemsCount:
                return False
        
        return True
    
    def _calculate_discount(self, coupon: CouponResponse, cart_value: float) -> float:
        """
        Calculate the discount amount for a coupon and cart value.
        
        For FLAT: returns discountValue
        For PERCENT: returns discountValue% of cart_value, capped by maxDiscountAmount if provided
        """
        if coupon.discountType == DiscountType.FLAT:
            return min(coupon.discountValue, cart_value)  # Can't discount more than cart value
        
        elif coupon.discountType == DiscountType.PERCENT:
            discount = (coupon.discountValue / 100) * cart_value
            if coupon.maxDiscountAmount is not None:
                discount = min(discount, coupon.maxDiscountAmount)
            return min(discount, cart_value)  # Can't discount more than cart value
        
        return 0

