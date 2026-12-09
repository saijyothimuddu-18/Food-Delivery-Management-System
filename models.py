from exceptions import BusinessRuleError,ConflictError
from abc import ABC, abstractmethod
class Customer():
    def __init__(self,customer_id:int, name:str, mobile:int, address:str):
        self.customer_id=customer_id
        self.name=name
        self.mobile=mobile
        self.address=address

    def to_dict(self) :
        return {"customer_id":self.customer_id,
                "name":self.name,
                "mobile":self.mobile,
                "address":self.address}            
    @staticmethod
    def validate_customer_name(name):
        if len(name.strip())<3:
            raise BusinessRuleError("Customer name should have atleast 3 charecters")
    @staticmethod        
    def validate_customer_mobile(mobile):
        if not (len(mobile)==10 and mobile.isdigit() and mobile.isascii()):
            raise BusinessRuleError("Customer Mobile must be 10 digit number")
    @staticmethod   
    def validate_customer_address(address):
        if len(address.strip())<=0:
            raise BusinessRuleError("Address cannot be empty")

class Restaurant():
    def __init__(self,restaurant_id:int,name:str,cuisine:str,is_open:bool):
        self.restaurant_id=restaurant_id
        self.name=name
        self.cuisine=cuisine
        self.is_open=is_open
    def to_dict(self)        :
        return {"restaurant_id":self.restaurant_id,
                "name":self.name,
                "cuisine":self.cuisine,
                "is_open":self.is_open}
            
class MenuItem() :
    def __init__(self,item_id:int,restaurant_id:int,item_name:str,price:float,type:str,is_available):
        self.item_id=item_id
        self.restaurant_id=restaurant_id
        self.item_name=item_name
        self.price=price
        self.type=type
        self.is_available=is_available
    def to_dict(self)        :
        return{"item_id":self.item_id,
               "restaurant_id":self.restaurant_id,
               "item_name":self.item_name,
               "price":self.price,
               "food_type":self.type,
               "is_available":self.is_available
               }
            
class Cart()        :
    max_qty=10
    min_qty=1
    def __init__(self,customer_id:int):
        self.customer_id=customer_id
        self.restaurant_id=None
        self.__item={}
        self.coupon=None
    def to_dict(self):
        return {"customer_id":self.customer_id,
                "restaurant_id":self.restaurant_id,
                "item":dict(self.__item),
                "coupon":self.coupon}
    def add_item(self,item,quantity):
        new_qty=self.__item.get(item.item_id,0)+quantity
        if self.restaurant_id is not None and  self.restaurant_id!=item.restaurant_id:
            raise ConflictError("One cart can have order from only one restaurant")
        
        if new_qty<self.min_qty or new_qty>self.max_qty:
            raise BusinessRuleError(f"Order quantity should be between {self.min_qty} and {self.max_qty}")
        self.restaurant_id=item.restaurant_id
        self.__item[item.item_id]=new_qty
    def get_items(self)        :
        return dict(self.__item)
    def update_item(self,item_id,quantity):
        if item_id not in self.__item:
            raise BusinessRuleError("Item is not in the cart")
        if quantity<self.min_qty or quantity>self.max_qty:
            raise BusinessRuleError(f"Order quantity should be between {self.min_qty} and {self.max_qty}")
        self.__item[item_id] =quantity
    def remove_item(self,item_id):
        if item_id not in self.__item:
            raise BusinessRuleError("Item is not in the cart")
        del self.__item[item_id]
        if len(self.__item)==0:
            self.restaurant_id=None
            self.coupon=None
    def clear_items(self)            :
        self.__item.clear()
        self.restaurant_id=None
        self.coupon=None
    def is_empty(self)        :
        return len(self.__item)==0
               
class Order()        :
    next_order_id=1
    @classmethod
    def generate_order_id(cls):
        order_id=cls.next_order_id
        cls.next_order_id=cls.next_order_id+1
        return order_id

    def __init__(self,order_id, customer_id, restaurant_id, item_snapshots, bill, payment_method, payment_status):
        self.order_id=order_id
        self.customer_id=customer_id
        self.restaurant_id=restaurant_id
        self.item_snapshots=item_snapshots
        self.bill=bill
        self.payment_method=payment_method
        self.payment_status=payment_status
        self.status="PLACED"
    def to_dict(self)  :
        return {"order_id":self.order_id,
                "customer_id":self.customer_id,
                "restaurant_id":self.restaurant_id,
                "items":self.item_snapshots,
                "bill":self.bill,
                "payment_method":self.payment_method,
                "payment_status":self.payment_status,
                "status":self.status } 

class payment (ABC)            :
    @abstractmethod
    def process_payment(self,amount:float):
        ...
class CODpayment(payment)        :
    def process_payment(self, amount):
        return "PENDING"
class UPIpayment(payment)    :
    def process_payment(self, amount):
        return "PAID"
Payment_classes={"COD":CODpayment,
                 "UPI":UPIpayment}   
def get_payment_processor(payment:str):
    key=payment.strip().upper()
    payment_class=Payment_classes.get(key)
    if payment_class is None:
        raise BusinessRuleError("Invalid payment method, Allowed: COD,UPI")
    return payment_class()    