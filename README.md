# Coupon Management System

A REST API for managing e-commerce coupons. Create coupons with rules, and the system will automatically find the best one for your users' carts.

## What This Does

This is a coupon system I built for an e-commerce platform. You can:
- Create coupons with all sorts of eligibility rules (user tiers, cart values, categories, etc.)
- Automatically pick the best coupon for a user based on their cart and profile
- Support both flat discounts (₹100 off) and percentage discounts (10% off)

When a user checks out, just send their cart and profile info, and you'll get back the best coupon that applies (or nothing if nothing matches). The system picks the coupon that gives the highest discount, with some tie-breaking rules to keep it consistent.

## Tech Stack

- Python 3.10+
- FastAPI (because it's fast and has great auto-generated docs)
- Pydantic for data validation
- In-memory storage (no database needed for this assignment, but easy to swap in later)

## Getting Started

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run the Server

```bash
python main.py
```

That's it! The server starts on `http://localhost:8000`

You can also use uvicorn directly if you prefer:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Check Out the Docs

FastAPI automatically generates interactive API docs. Once the server is running:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

The Swagger UI is super handy - you can test all the endpoints right there without writing any code.

### Sample Data

The app automatically loads some sample coupons when it starts up, so you can test things out right away. If you want to reload them manually, just run:

```bash
python seed_data.py
```

## API Endpoints

### Create a Coupon
**POST** `/coupons`

Create a new coupon. If a coupon with the same code already exists, you'll get a 400 error.

Example request:
```json
{
  "code": "WELCOME100",
  "description": "Welcome discount for new customers",
  "discountType": "FLAT",
  "discountValue": 100.0,
  "startDate": "2024-01-01T00:00:00",
  "endDate": "2024-12-31T23:59:59",
  "usageLimitPerUser": 1,
  "eligibility": {
    "allowedUserTiers": ["NEW"],
    "firstOrderOnly": true
  }
}
```

### List All Coupons
**GET** `/coupons`

Get all the coupons in the system. Useful for debugging.

### Get a Specific Coupon
**GET** `/coupons/{code}`

Get one coupon by its code. Returns 404 if it doesn't exist.

### Find the Best Coupon
**POST** `/coupons/best`

This is the main endpoint. Send a user's profile and cart, and get back the best coupon that applies.

Example request:
```json
{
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
        "unitPrice": 1500.0,
        "quantity": 1
      },
      {
        "productId": "p2",
        "category": "fashion",
        "unitPrice": 500.0,
        "quantity": 2
      }
    ]
  }
}
```

The response includes the best coupon (or null), the discount amount, and the final cart value after discount.

## How It Picks the Best Coupon

The system goes through all coupons and filters them based on:
1. **Date validity** - coupon must be active
2. **Eligibility rules** - all the user and cart criteria must match
3. **Usage limits** - if specified (though we don't track actual usage in this version)

Then from all eligible coupons, it picks the one with:
1. Highest discount amount
2. If tied, earliest expiration date
3. If still tied, alphabetically first code

This keeps the selection deterministic and predictable.

## Eligibility Rules

You can set up all kinds of rules for when a coupon applies. All fields are optional - if you don't specify something, that check is skipped.

### User Rules
- `allowedUserTiers` - Only for certain user tiers like ["NEW", "REGULAR", "GOLD"]
- `minLifetimeSpend` - User must have spent at least this much historically
- `minOrdersPlaced` - User must have placed at least this many orders
- `firstOrderOnly` - Only valid for a user's first order
- `allowedCountries` - Only for users in certain countries like ["IN", "US"]

### Cart Rules
- `minCartValue` - Cart must be worth at least this much
- `applicableCategories` - At least one item must be from these categories
- `excludedCategories` - Cart must NOT have any items from these categories
- `minItemsCount` - Cart must have at least this many items total

Mix and match these however you want. For example, you could create a coupon that's only for GOLD tier users in India, buying electronics, with a cart value over ₹5000.

## Testing

I haven't added automated tests yet, but you can test everything using:

1. **The Swagger UI** at http://localhost:8000/docs - super easy to use
2. **curl** commands if you're into that
3. **Postman** or any other API client

Here are some quick curl examples:

Create a coupon:
```bash
curl -X POST "http://localhost:8000/coupons" \
  -H "Content-Type: application/json" \
  -d '{
    "code": "TEST100",
    "description": "Test coupon",
    "discountType": "FLAT",
    "discountValue": 100.0,
    "startDate": "2024-01-01T00:00:00",
    "endDate": "2024-12-31T23:59:59",
    "eligibility": {}
  }'
```

Find best coupon:
```bash
curl -X POST "http://localhost:8000/coupons/best" \
  -H "Content-Type: application/json" \
  -d '{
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
          "unitPrice": 2000.0,
          "quantity": 1
        }
      ]
    }
  }'
```

## Demo Login

For reviewers:
- Email: `hire-me@anshumat.org`
- Password: `HireMe@2025!`

Note: This is just a backend API, so there's no actual login system. These credentials are just documented here as requested.

## Project Structure

```
.
├── main.py              # FastAPI app and routes
├── models.py            # Data models (Pydantic)
├── coupon_service.py    # The actual business logic
├── storage.py           # In-memory storage (easy to swap for a DB)
├── seed_data.py         # Sample coupons
├── requirements.txt     # Dependencies
└── README.md           # This file
```

## Some Design Choices I Made

**In-memory storage**: The assignment said it's optional, so I kept it simple. The storage is abstracted behind an interface, so swapping in a real database later would be straightforward.

**Duplicate codes**: If you try to create a coupon with a code that already exists, it rejects it with a 400 error. Seemed like the right thing to do.

**Usage limits**: The `usageLimitPerUser` field is there, but I'm not actually tracking usage in this version. In production, you'd need a separate table or service to track who used what.

**First order detection**: If you don't explicitly say whether it's a first order, the system checks if `ordersPlaced` is 0.

**Discount calculation**: 
- Flat discounts are straightforward - just apply the amount (but never more than the cart value)
- Percentage discounts calculate the percentage, then cap it at `maxDiscountAmount` if you set one, and also cap it at the cart value (can't discount more than the cart is worth)

## AI Usage

I used AI tools (Claude/Cursor) to help build this. The AI helped with:
- Setting up the project structure
- Writing the eligibility checking logic
- Figuring out the best coupon selection algorithm
- Writing documentation

Main prompts I used:
- "Build a Coupon Management System with FastAPI that supports creating coupons and finding the best matching coupon"
- "Implement eligibility evaluation logic that checks user and cart attributes"
- "Create a deterministic best coupon selection algorithm based on discount amount, endDate, and code"

The core logic and API design came from iterating with the AI assistant.

## Things I'd Add Next

If I were to keep working on this:
- Unit tests (definitely need these)
- Actually track coupon usage for the `usageLimitPerUser` feature
- Add a real database (PostgreSQL would be nice)
- Authentication/authorization
- Analytics on which coupons are being used
- Support stacking multiple coupons
- Notifications when coupons are about to expire
- Caching for better performance

##Vercel link : coupon-management-qsczefpil-bhanubalhara4-gmailcoms-projects.vercel.app
