from exceptions import BusinessRuleError
from datetime import datetime
import os

VALID_COUPONS = ("SAVE10", "FLAT50")
ORDER_STATUSES = ("PLACED", "ACCEPTED", "PREPARING","OUT_FOR_DELIVERY", "DELIVERED") 
TERMINAL_STATUSES = ("DELIVERED", "CANCELLED")
PAYMENT_STATUSES = ("PENDING", "PAID", "REFUNDED", "CANCELLED")
LOG_FILE = "orders.log"

def line_total(unitprice,quantity):
    return round(unitprice*quantity,2)
def calculate_subtotal(cart_details):
    list_total=[line_total(c["price"],c["quantity"]) for c in cart_details]
    return sum(list_total)
def calculate_discount(subtotal:int,coupon:str|None=None):
    if coupon is None:
        return 0
    if coupon.strip().upper()  not in VALID_COUPONS:
        raise BusinessRuleError("Not a Valid Coupon")
    if(coupon.strip().upper()=="SAVE10") and (subtotal>=300):
        discount=subtotal*0.1
        if discount>100:
            return 100
        return round(discount,2)
    elif (coupon.strip().upper()=="FLAT50") and subtotal>=500:
        return 50
    else:
        return 0

def is_coupon_eligible(subtotal, coupon):
    return calculate_discount(subtotal,coupon)>0

def calculate_delivery(subtotal:int) :
    return 40 if subtotal<500 else 0

def calculate_packaging(subtotal:int):
    return 20 if subtotal>0 else 0

def calculate_tax(subtotal:int ,discount:float):
    return round(((subtotal-discount)*0.05),2)

def calculate_final(subtotal,discount,tax,deliveryfee,packaging):
    return round((subtotal+tax+deliveryfee+packaging-discount),2)

def build_bill(lines, coupon=None):
    subtotal=calculate_subtotal(lines)
    discount=calculate_discount(subtotal,coupon)
    delivery_fee=calculate_delivery(subtotal)
    packaging_fee=calculate_packaging(subtotal)
    tax=calculate_tax(subtotal,discount)
    final_amount=calculate_final(subtotal,discount,tax,delivery_fee,packaging_fee)
    return {"subtotal":subtotal,
            "coupon":coupon,
            "discount":discount,
            "tax":tax,
            "delivery_fee":delivery_fee,
            "packaging_fee":packaging_fee,
            "final_amount":final_amount
            }
def log_event(order_id,event,status,amount):
    line=f"{datetime.now().isoformat(timespec='seconds')}|order id={order_id}|event ={event}|status={status}|amount={amount:.2f}\n"
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line)
        return None
    except OSError as e:
        return  f"logging worning {e}"
def read_log()    :
    if not os.path.exists(LOG_FILE):
        return []
    with open(LOG_FILE,"r",encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f if line.strip()]