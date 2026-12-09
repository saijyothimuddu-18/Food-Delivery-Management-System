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