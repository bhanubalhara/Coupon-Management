"""
Pydantic models for request/response validation.
"""

from pydantic import BaseModel, Field, model_validator
from typing import Optional, List
from datetime import datetime
from enum import Enum


class DiscountType(str, Enum):
    """Discount type enumeration."""
    FLAT = "FLAT"
    PERCENT = "PERCENT"


class Eligibility(BaseModel):
    """Eligibility criteria for coupons."""
    # User-based attributes
    allowedUserTiers: Optional[List[str]] = Field(None, description="List of allowed user tiers (e.g., ['NEW', 'REGULAR', 'GOLD'])")
    minLifetimeSpend: Optional[float] = Field(None, ge=0, description="Minimum total historical spend")
    minOrdersPlaced: Optional[int] = Field(None, ge=0, description="Minimum number of past completed orders")
    firstOrderOnly: Optional[bool] = Field(None, description="If true, coupon is only valid for first order")
    allowedCountries: Optional[List[str]] = Field(None, description="List of allowed country codes (e.g., ['IN', 'US'])")
    
    # Cart-based attributes
    minCartValue: Optional[float] = Field(None, ge=0, description="Minimum total cart value before discount")
    applicableCategories: Optional[List[str]] = Field(None, description="List of product categories (coupon valid if at least one item is from these)")
    excludedCategories: Optional[List[str]] = Field(None, description="Categories that must not appear in cart")
    minItemsCount: Optional[int] = Field(None, ge=0, description="Minimum number of total items in cart (sum of quantities)")


class CouponCreate(BaseModel):
    """Request model for creating a coupon."""
    code: str = Field(..., description="Unique coupon code (e.g., 'WELCOME100')")
    description: str = Field(..., description="Short human-readable description")
    discountType: DiscountType = Field(..., description="Type of discount: FLAT or PERCENT")
    discountValue: float = Field(..., gt=0, description="Discount amount (for FLAT) or percentage (for PERCENT)")
    maxDiscountAmount: Optional[float] = Field(None, ge=0, description="Maximum discount amount (relevant for PERCENT discounts)")
    startDate: datetime = Field(..., description="Coupon validity start date")
    endDate: datetime = Field(..., description="Coupon validity end date")
    usageLimitPerUser: Optional[int] = Field(None, ge=1, description="Maximum number of times a user can use this coupon")
    eligibility: Eligibility = Field(..., description="Eligibility criteria")
    
    @model_validator(mode='after')
    def validate_dates(self):
        """Ensure endDate is after startDate."""
        if self.endDate <= self.startDate:
            raise ValueError("endDate must be after startDate")
        return self


class CouponResponse(BaseModel):
    """Response model for coupon data."""
    code: str
    description: str
    discountType: DiscountType
    discountValue: float
    maxDiscountAmount: Optional[float]
    startDate: datetime
    endDate: datetime
    usageLimitPerUser: Optional[int]
    eligibility: Eligibility


class UserContext(BaseModel):
    """User context information."""
    userId: str = Field(..., description="Unique user identifier")
    userTier: str = Field(..., description="User tier (e.g., 'NEW', 'REGULAR', 'GOLD')")
    country: str = Field(..., description="Country code (e.g., 'IN', 'US')")
    lifetimeSpend: float = Field(0, ge=0, description="Total historical spend")
    ordersPlaced: int = Field(0, ge=0, description="Number of completed orders")


class CartItem(BaseModel):
    """Individual cart item."""
    productId: str = Field(..., description="Product identifier")
    category: str = Field(..., description="Product category")
    unitPrice: float = Field(..., ge=0, description="Unit price")
    quantity: int = Field(..., ge=1, description="Quantity")


class Cart(BaseModel):
    """Shopping cart with items."""
    items: List[CartItem] = Field(..., min_items=1, description="List of cart items")
    
    @property
    def cartValue(self) -> float:
        """Calculate total cart value."""
        return sum(item.unitPrice * item.quantity for item in self.items)
    
    @property
    def totalItemsCount(self) -> int:
        """Calculate total number of items (sum of quantities)."""
        return sum(item.quantity for item in self.items)
    
    def get_categories(self) -> List[str]:
        """Get list of unique categories in the cart."""
        return list(set(item.category for item in self.items))


class BestCouponRequest(BaseModel):
    """Request model for finding the best coupon."""
    userContext: UserContext = Field(..., description="User context information")
    cart: Cart = Field(..., description="Shopping cart")
    isFirstOrder: Optional[bool] = Field(None, description="Whether this is the user's first order (if not provided, inferred from ordersPlaced)")


class BestCouponResponse(BaseModel):
    """Response model for best coupon result."""
    coupon: Optional[CouponResponse] = Field(None, description="Best matching coupon, or null if none applies")
    discountAmount: float = Field(0, ge=0, description="Computed discount amount")
    finalCartValue: float = Field(..., ge=0, description="Final cart value after discount")

