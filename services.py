import data 
import utils
from exceptions import ConflictError,NotFoundError,BusinessRuleError
from models import Customer,Cart

def registercustomer(customer_id,name,mobile,address):
    Customer.validate_customer_name(name)
    Customer.validate_customer_mobile(mobile)
    Customer.validate_customer_address(address)
    if customer_id in data.Customers:
        raise ConflictError("Customer Id already present")
    if any(c.mobile==mobile for c in data.Customers.values()):
        raise ConflictError("Customer Mobile already exists")
    customer=Customer(customer_id,name,mobile,address)    
    data.Customers[customer_id]=customer
    return customer.to_dict()
def _get_customer(customer_id):
    cust=data.Customers.get(customer_id)
    if cust is None:
        raise NotFoundError("Customer not found")
    return cust
def getcustomer(customer_id):
    return _get_customer(customer_id).to_dict()

def get_list_restaurants(cuisine=None, is_open=None):
    list_restaurants=[r for r in data.Restarunts.values()
                      if((cuisine is None or r.cuisine.strip().upper()==cuisine.strip().upper())
                         and is_open is None or r.is_open==is_open)]
    result=[l.to_dict() for l in list_restaurants] 
    return result
def _get_restaurant(restaurant_id):
    restaurant=data.Restarunts.get(restaurant_id)
    if restaurant is None:
        raise NotFoundError("Restaurant not found")
    return restaurant
def get_restaurant(restaurant_id):
    return _get_restaurant(restaurant_id).to_dict()
def get_restaurant_menu(restaurant_id,food_type=None,is_available=None):
    _get_restaurant(restaurant_id)
    menu=[m for m in data.MenuItems.values()
          if ((m.restaurant_id==restaurant_id) 
          and  (food_type is None or m.food_type.lower()==food_type.lower()) 
          and  (is_available is None or m.is_available==is_available))]
    result=[m.to_dict() for m in menu]  
    return result  

def _get_item(item_id):
    item=data.MenuItems.get(item_id)
    if item is None:
        raise NotFoundError("Mneu Item not found")
    return item
def _get_cart(customer_id):
    if customer_id not in data.Carts:
        data.Carts[customer_id]=Cart(customer_id)
    return data.Carts[customer_id]
def cart_details(cart):
    details=[]
    for item_id,qty in cart.get_items().items():
        item=_get_item(item_id)
        item_details={"item_id":item.item_id,"item_name":item.item_name,
                      "price":item.price,"quantity":qty,"line_total":utils.line_total(item.price,qty)}
        details.append(item_details)
    return details        

def view_cart(customer_id):
    _get_customer(customer_id)
    cart=_get_cart(customer_id)
    cart_dts=cart_details(cart)
    sub_total=utils.calculate_subtotal(cart_dts)
    restaurant_id=cart.restaurant_id
    coupon=cart.coupon
    return {"customer_id":customer_id,"restaurant_id":restaurant_id,"items":cart_dts,"sub_total":sub_total,"coupon":coupon}
def add_to_cart(customer_id,item_id,quantity):
    _get_customer(customer_id)
    item=_get_item(item_id)
    restaurant=_get_restaurant(item.restaurant_id)
    if not restaurant.is_open:
        raise ConflictError("Restaurant is not open")
    if not item.is_available:
        raise ConflictError("Item is not available")
    if quantity<1:
        raise BusinessRuleError("Quantity cannot be less than 1")
    _get_cart(customer_id).add_item(item,quantity)
    return view_cart(customer_id)

def _recheck_coupon(cart):
    subtotal=utils.calculate_subtotal(cart_details(cart))
    if cart.coupon  and not utils.is_coupon_eligible(subtotal,cart.coupon):
        old,cart.coupon=cart.coupon,None
        return f"coupon {old} removed:no longer valid"
    return None
def update_cart(customer_id,item_id,quantity):
    _get_customer(customer_id)
    cart=_get_cart(customer_id)
    item=cart.get_items()
    if item_id not in item:
        raise BusinessRuleError("Item not found") 
    cart.update_item(item_id,quantity) 
    message=_recheck_coupon(cart)  
    result=view_cart(customer_id)
    if message:
        result["message"]=message
    return result  
def remove_cart(customer_id,item_id) :
    _get_customer(customer_id)
    cart=_get_cart(customer_id)
    item=cart.get_items()
    if item_id not in item:
        raise BusinessRuleError("Item not found") 
    cart.remove_item(item_id) 
    message=_recheck_coupon(cart)  
    result=view_cart(customer_id)
    if message:
        result["message"]=message
    return result 
def clear_cart(customer_id) :   
   _get_customer(customer_id)
   cart=_get_cart(customer_id)
   cart.clear_items()
   return view_cart(customer_id)
def apply_coupon(customer_id,coupon):
    coupon_code=coupon.strip().upper()
    _get_customer(customer_id)
    cart=_get_cart(customer_id)
    if cart.is_empty():
        raise BusinessRuleError("Cart is empty")
    if coupon_code not in utils.VALID_COUPONS:
        raise BusinessRuleError("Coupon is not valid ")
    subtotal=utils.calculate_subtotal(cart_details(cart))
    if not utils.is_coupon_eligible(subtotal,coupon_code):
        raise BusinessRuleError("Coupon is not eligible")
    cart.coupon=coupon_code
    return get_bill(customer_id)
def get_bill(customer_id):
    _get_customer(customer_id)
    cart=_get_cart(customer_id)
    if cart.is_empty():
        raise BusinessRuleError("Cart is empty")
    coupon=cart.coupon
    return utils.build_bill(cart_details(cart),coupon)    