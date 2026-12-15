from fastapi import FastAPI,Request,Path
import schemas
import services
from exceptions import BusinessRuleError, ConflictError,NotFoundError
from fastapi.responses import JSONResponse

app=FastAPI()
@app.exception_handler(BusinessRuleError)
def Validationerror(req:Request,ex:BusinessRuleError):
    return JSONResponse(status_code=400, content={"details":str(ex)})
@app.exception_handler(ConflictError)
def Conflicterror(req:Request,ex:ConflictError):
    return JSONResponse(status_code=409,content={"details":str(ex)})
@app.exception_handler(NotFoundError)
def Notfounderror(req:Request,ex:NotFoundError):
    return JSONResponse(status_code=404,content={"details":str(ex)})


@app.get("/home")
def home():
    return {"message":"Welcome to the Food Delivary System"}
@app.post("/customer",status_code=201)
def register_customer(req: schemas.Customerregistrationrequest):
    return services.registercustomer(req.customer_id,req.name,req.mobile,req.address)
@app.get("/customers/{customer_id}")
def get_customer(customer_id:int=Path(gt=0) ):
    return services.getcustomer(customer_id)

@app.get("/restaurants")
def getrestaurants():
    return services.get_list_restaurants()
@app.get("/restaurants/{restaurant_id}/menu")
def get_menu(restaurant_id:int=Path(gt=0),
             food_type:str|None=None,
             is_available:bool|None=None):
    return services.get_restaurant_menu(restaurant_id,food_type,is_available)

@app.get("/cart/{customer_id}")
def getcart(customer_id:int=Path(gt=0)):
    return services.view_cart(customer_id)
@app.post("/cart/{customer_id}/add")
def add_to_cart(req:schemas.AddtoCartrequest, customer_id:int=Path(gt=0)):
    return services.add_to_cart(customer_id,req.item_id,req.quantity)
@app.post("/cart/{customer_id}/update")
def update_cart(req:schemas.AddtoCartrequest,customer_id:int=Path(gt=0)):
    return services.update_cart(customer_id,req.item_id,req.quantity)
@app.post("/cart/{customer_id}/remove")
def remove_cart(req:schemas.RemoveCartrequest, customer_id:int=Path(gt=0)):
    return services.remove_cart(customer_id,req.item_id)
@app.post("/cart/{customer_id}/clear")
def clear_cart(customer_id:int=Path(gt=0)):
    return services.clear_cart(customer_id)
@app.post("/cart/{customer_id}/coupon")
def apply_coupon(req:schemas.Applycouponrequest, customer_id:int=Path(gt=0)):
    return services.apply_coupon(customer_id,req.coupon_code)
@app.get("/cart/{customer_id}/bill")
def gettbill(customer_id:int=Path(gt=0)):
    return services.get_bill(customer_id)

@app.post("/orders",status_code=201)
def plcae_order(req:schemas.Createorderrequest):
    return services.place_order(req.customer_id,req.payment_method)
@app.get("/orders/{order_id}")
def get_order(order_id:int=Path(gt=0)):
    return services.get_oder(order_id)
@app.get("/customers/{customer_id}/orders")
def get_customer_orders(customer_id:int=Path(gt=0)):
    return services.get_customer_orders(customer_id)
@app.post("/orders/{order_id}/status")
def update_order_status(req:schemas.updateorderstatusrequest, order_id:int=Path(gt=0)):
    return services.update_order_status(order_id,req.status)
@app.post("/orders/{order_id}/cancel")
def Cancel_order(order_id:int=Path(gt=0)):
    return services.cancel_order(order_id)

@app.get("/reports/summary")
def get_summary():
    return services.get_summary()