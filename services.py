import data 
from exceptions import ConflictError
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
