"""
Example usage of the Coupon Management API.
This script demonstrates how to interact with the API endpoints.
"""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8000"


def create_sample_coupon():
    """Example: Create a new coupon."""
    url = f"{BASE_URL}/coupons"
    
    coupon_data = {
        "code": "SUMMER2024",
        "description": "Summer sale - 20% off",
        "discountType": "PERCENT",
        "discountValue": 20.0,
        "maxDiscountAmount": 1000.0,
        "startDate": datetime.now().isoformat(),
        "endDate": (datetime.now() + timedelta(days=30)).isoformat(),
        "usageLimitPerUser": 1,
        "eligibility": {
            "minCartValue": 2000.0,
            "applicableCategories": ["electronics", "fashion"],
        }
    }
    
    response = requests.post(url, json=coupon_data)
    print(f"Create Coupon Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.json()


def list_all_coupons():
    """Example: List all coupons."""
    url = f"{BASE_URL}/coupons"
    response = requests.get(url)
    print(f"\nList Coupons Status: {response.status_code}")
    print(f"Total Coupons: {len(response.json())}")
    return response.json()


def find_best_coupon():
    """Example: Find the best coupon for a user and cart."""
    url = f"{BASE_URL}/coupons/best"
    
    request_data = {
        "userContext": {
            "userId": "u123",
            "userTier": "GOLD",
            "country": "IN",
            "lifetimeSpend": 15000.0,
            "ordersPlaced": 25
        },
        "cart": {
            "items": [
                {
                    "productId": "p1",
                    "category": "electronics",
                    "unitPrice": 3000.0,
                    "quantity": 1
                },
                {
                    "productId": "p2",
                    "category": "fashion",
                    "unitPrice": 1000.0,
                    "quantity": 2
                }
            ]
        },
        "isFirstOrder": False
    }
    
    response = requests.post(url, json=request_data)
    print(f"\nFind Best Coupon Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.json()


if __name__ == "__main__":
    print("=" * 50)
    print("Coupon Management API - Example Usage")
    print("=" * 50)
    print("\nMake sure the server is running on http://localhost:8000")
    print("Start the server with: python main.py")
    print("\n" + "=" * 50)
    
    try:
        # List existing coupons
        print("\n1. Listing all coupons...")
        list_all_coupons()
        
        # Create a new coupon
        print("\n2. Creating a new coupon...")
        create_sample_coupon()
        
        # Find best coupon
        print("\n3. Finding best coupon...")
        find_best_coupon()
        
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to the server.")
        print("Please make sure the server is running on http://localhost:8000")
    except Exception as e:
        print(f"\n❌ Error: {e}")

