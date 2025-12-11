"""
In-memory storage for coupons.
"""

from typing import Optional, List, Dict
from models import CouponResponse


class Storage:
    """Abstract storage interface."""
    
    def save_coupon(self, coupon: CouponResponse) -> None:
        """Save a coupon."""
        raise NotImplementedError
    
    def get_coupon(self, code: str) -> Optional[CouponResponse]:
        """Get a coupon by code."""
        raise NotImplementedError
    
    def get_all_coupons(self) -> List[CouponResponse]:
        """Get all coupons."""
        raise NotImplementedError


class InMemoryStorage(Storage):
    """In-memory storage implementation."""
    
    def __init__(self):
        """Initialize empty storage."""
        self._coupons: Dict[str, CouponResponse] = {}
    
    def save_coupon(self, coupon: CouponResponse) -> None:
        """Save a coupon to memory."""
        self._coupons[coupon.code] = coupon
    
    def get_coupon(self, code: str) -> Optional[CouponResponse]:
        """Get a coupon by code."""
        return self._coupons.get(code)
    
    def get_all_coupons(self) -> List[CouponResponse]:
        """Get all coupons."""
        return list(self._coupons.values())
    
    def clear(self) -> None:
        """Clear all coupons (useful for testing)."""
        self._coupons.clear()

