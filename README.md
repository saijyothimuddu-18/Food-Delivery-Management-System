# Food Delivery System (V2)

A REST API for a food delivery service, built with **FastAPI**. Customers can register, browse restaurants and menus, manage a cart, apply coupons, place orders, track them through each status, and cancel them. Admins can view a sales summary. Order events are written to a log file.

All data is kept **in memory**, so it resets each time the server restarts. Restaurants and menu items are loaded from `data.py` at startup.

---

## Features

- **Customer management**: register and look up customers, with validation and duplicate checks
- **Restaurants and menus**: list restaurants and filter a menu by food type and availability
- **Cart management**: add, update, remove and clear items; one restaurant per cart; 1–10 of each item
- **Coupons and billing**: `SAVE10` and `FLAT50` coupons, plus delivery fee, packaging fee and 5% tax
- **Orders**: place orders with COD or UPI payment, track status, cancel
- **Reports**: totals for orders, deliveries, cancellations, pending orders and revenue
- **Event logging**: every order placement, status change and cancellation is added to `orders.log`

---

## Project Structure

```
Food Delivary System V2/
├── main.py            # FastAPI app, routes and exception handlers
├── services.py        # Business logic for customers, cart, billing, orders, reports
├── models.py          # Domain classes: Customer, Restaurant, MenuItem, Cart, Order, payment processors
├── schemas.py         # Pydantic request models (input validation)
├── utils.py           # Billing calculations, constants, order event logging
├── data.py            # In-memory data store with seeded restaurants and menu items
├── exceptions.py      # Custom exceptions: NotFoundError, BusinessRuleError, ConflictError
├── requirements.txt   # Python dependencies
└── orders.log         # Order event log (created at runtime)
```

---

## Getting Started

### Prerequisites

- Python 3.10 or later (the code uses `str | None` type hints)

### Installation

```bash
# Create and activate a virtual environment
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Run the server

```bash
uvicorn main:app --reload
```

The API runs at `http://127.0.0.1:8000`.
Interactive docs (Swagger UI) are at `http://127.0.0.1:8000/docs`.

---

## API Endpoints

### General

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/home` | Welcome message |

### Customers

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/customer` | Register a new customer (returns **201 Created**) |
| GET | `/customers/{customer_id}` | Get customer details |
| GET | `/customers/{customer_id}/orders` | List all orders for a customer |

**Register customer: request body**
```json
{
  "customer_id": 1,
  "name": "Ravi Kumar",
  "mobile": "9876543210",
  "address": "12 MG Road, Hyderabad"
}
```

### Restaurants and Menu

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/restaurants` | List all restaurants |
| GET | `/restaurants/{restaurant_id}/menu` | Get a restaurant's menu. Optional query params: `food_type`, `is_available` |

### Cart

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/cart/{customer_id}` | View cart |
| POST | `/cart/{customer_id}/add` | Add an item: `{"item_id": 1001, "quantity": 2}` |
| POST | `/cart/{customer_id}/update` | Change an item's quantity: `{"item_id": 1001, "quantity": 3}` |
| POST | `/cart/{customer_id}/remove` | Remove an item: `{"item_id": 1001}` |
| POST | `/cart/{customer_id}/clear` | Empty the cart |
| POST | `/cart/{customer_id}/coupon` | Apply a coupon: `{"coupon_code": "SAVE10"}` |
| GET | `/cart/{customer_id}/bill` | Get the bill breakdown |

### Orders

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/orders` | Place an order (returns **201 Created**): `{"customer_id": 1, "payment_method": "UPI"}` |
| GET | `/orders/{order_id}` | Get order details |
| POST | `/orders/{order_id}/status` | Move the order to its next status: `{"status": "ACCEPTED"}` |
| POST | `/orders/{order_id}/cancel` | Cancel an order |

### Reports

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/reports/summary` | Totals for orders, deliveries, cancellations, pending orders and revenue |

---

## Business Rules

### Customers
- Name: at least 3 characters, letters and spaces only, starting with a letter
- Mobile: exactly 10 digits, unique across customers
- Address: cannot be empty
- Customer ID: positive integer, unique

### Cart
- A cart can hold items from **one restaurant only**
- Quantity per item must be between **1 and 10**
- Items can only be added if the restaurant is open and the item is available
- If an update or removal makes the applied coupon invalid, the coupon is removed and the response says so

### Billing

| Component | Rule |
|-----------|------|
| Subtotal | Sum of (price × quantity) for each item |
| Discount | `SAVE10`: 10% off when subtotal ≥ ₹300, up to ₹100 · `FLAT50`: ₹50 off when subtotal ≥ ₹500 |
| Delivery fee | ₹40 if subtotal < ₹500, otherwise free |
| Packaging fee | ₹20 |
| Tax | 5% of (subtotal − discount) |
| **Final amount** | subtotal − discount + tax + delivery fee + packaging fee |

### Payments

| Method | Status at order time | On delivery | On cancellation |
|--------|---------------------|-------------|-----------------|
| `COD` | `PENDING` | `PAID` | `CANCELLED` |
| `UPI` | `PAID` | `PAID` | `REFUNDED` |

Payment processing uses an abstract `payment` base class with `CODpayment` and `UPIpayment` subclasses. To add a new payment method, add a subclass and register it in `Payment_classes` in `models.py`.

### Order Status Flow

```
PLACED → ACCEPTED → PREPARING → OUT_FOR_DELIVERY → DELIVERED
   │         │
   └────┬────┘
        ↓
    CANCELLED
```

- Status can only move **one step forward** at a time
- `DELIVERED` and `CANCELLED` are final; no further changes are allowed
- Only orders that are `PLACED` or `ACCEPTED` can be cancelled

---

## Error Handling

Successful requests return **200 OK**, except `POST /customer` and `POST /orders`, which create a resource and return **201 Created**.

Custom exceptions are mapped to HTTP status codes in `main.py`:

| Exception | HTTP Status | When |
|-----------|-------------|------|
| `BusinessRuleError` | 400 Bad Request | A business rule is broken (empty cart, invalid coupon, bad quantity) |
| `NotFoundError` | 404 Not Found | Customer, restaurant, item or order doesn't exist |
| `ConflictError` | 409 Conflict | Duplicate customer, items from two restaurants, invalid status change |
| *(Pydantic)* | 422 Unprocessable Entity | The request body fails schema validation |

Error responses look like this:
```json
{ "details": "Cart is empty" }
```

---

## Event Logging

Order events are added to `orders.log`, one line per event:

```
2026-12-09T22:21:00|order id=1|event =ORDER_PLACED|status=PLACED|amount=605.90
2026-12-09T22:22:05|order id=1|event =STATUS_UPDATE|status=ACCEPTED|amount=605.90
```

Logged events: `ORDER_PLACED`, `STATUS_UPDATE`, `ORDER_CANCELLED`. If the log file can't be written, the API still completes the request and adds a `warning` field to the response.

---

## Seed Data

### Restaurants

| ID | Name | Cuisine | Open |
|----|------|---------|------|
| 101 | Spice Kitchen | Indian | ✅ |
| 102 | Pizza Corner | Italian | ✅ |
| 103 | Green Bowl | Healthy | ❌ |

### Menu Items

| ID | Restaurant | Item | Price (₹) | Type |
|----|-----------|------|-----------|------|
| 1001 | 101 | Chicken Biryani | 220 | Non-veg |
| 1002 | 101 | Paneer Biryani | 180 | Veg |
| 1003 | 101 | Gulab Jamun | 60 | Veg |
| 2001 | 102 | Margherita Pizza | 250 | Veg |
| 2002 | 102 | Garlic Bread | 120 | Veg |
| 2003 | 102 | Chicken Pizza | 320 | Non-veg |
| 3001 | 103 | Veg Salad | 150 | Veg |

---

## Example Workflow

```bash
# 1. Register a customer
curl -X POST http://127.0.0.1:8000/customer \
  -H "Content-Type: application/json" \
  -d '{"customer_id": 1, "name": "Ravi Kumar", "mobile": "9876543210", "address": "12 MG Road"}'

# 2. Add items to the cart
curl -X POST http://127.0.0.1:8000/cart/1/add \
  -H "Content-Type: application/json" \
  -d '{"item_id": 1001, "quantity": 2}'

# 3. Apply a coupon
curl -X POST http://127.0.0.1:8000/cart/1/coupon \
  -H "Content-Type: application/json" \
  -d '{"coupon_code": "SAVE10"}'

# 4. Place the order
curl -X POST http://127.0.0.1:8000/orders \
  -H "Content-Type: application/json" \
  -d '{"customer_id": 1, "payment_method": "UPI"}'

# 5. Move the order to its next status
curl -X POST http://127.0.0.1:8000/orders/1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "ACCEPTED"}'

# 6. View the summary report
curl http://127.0.0.1:8000/reports/summary
```

---

## Tech Stack

- **FastAPI**: web framework
- **Uvicorn**: ASGI server
- **Pydantic**: request validation
