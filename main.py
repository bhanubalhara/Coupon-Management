"""
Coupon Management System - Main Application
A simple HTTP service for managing and applying e-commerce coupons.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from typing import Optional, List
import uvicorn

from models import (
    CouponCreate,
    CouponResponse,
    UserContext,
    Cart,
    CartItem,
    BestCouponRequest,
    BestCouponResponse,
)
from coupon_service import CouponService
from storage import InMemoryStorage
from seed_data import seed_coupons

app = FastAPI(
    title="Coupon Management System",
    description="A simple e-commerce coupon management API",
    version="1.0.0",
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize storage and service
storage = InMemoryStorage()
coupon_service = CouponService(storage)

# Seed initial data on startup
@app.on_event("startup")
async def startup_event():
    """Initialize seed data when the application starts."""
    seed_coupons(storage, coupon_service)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Coupon Management System API",
        "version": "1.0.0",
        "endpoints": {
            "POST /coupons": "Create a new coupon",
            "GET /coupons": "List all coupons",
            "GET /coupons/{code}": "Get a specific coupon by code",
            "POST /coupons/best": "Get the best matching coupon for a user and cart",
        },
    }


@app.post("/coupons", response_model=CouponResponse, status_code=201)
async def create_coupon(coupon: CouponCreate):
    """
    Create a new coupon.
    
    If a coupon with the same code already exists, it will be rejected with a 400 error.
    """
    try:
        created_coupon = coupon_service.create_coupon(coupon)
        return created_coupon
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/coupons", response_model=List[CouponResponse])
async def list_coupons():
    """List all coupons (useful for debugging and testing)."""
    coupons = coupon_service.get_all_coupons()
    return coupons


@app.get("/coupons/{code}", response_model=CouponResponse)
async def get_coupon(code: str):
    """Get a specific coupon by its code."""
    coupon = coupon_service.get_coupon(code)
    if not coupon:
        raise HTTPException(status_code=404, detail=f"Coupon with code '{code}' not found")
    return coupon


@app.post("/coupons/best", response_model=BestCouponResponse)
async def get_best_coupon(request: BestCouponRequest):
    """
    Get the best matching coupon for a given user context and cart.
    
    The system evaluates all coupons and returns the one with:
    1. Highest discount amount
    2. If tied, earliest endDate
    3. If still tied, lexicographically smaller code
    
    Returns null if no eligible coupon is found.
    """
    try:
        result = coupon_service.find_best_coupon(
            user_context=request.userContext,
            cart=request.cart,
            is_first_order=request.isFirstOrder if hasattr(request, 'isFirstOrder') else None,
        )
        
        if result:
            return BestCouponResponse(
                coupon=result["coupon"],
                discountAmount=result["discount_amount"],
                finalCartValue=result["final_cart_value"],
            )
        else:
            return BestCouponResponse(
                coupon=None,
                discountAmount=0,
                finalCartValue=request.cart.cartValue,
            )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

