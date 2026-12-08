import data 
from exceptions import ConflictError,NotFoundError
from models import Customer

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
