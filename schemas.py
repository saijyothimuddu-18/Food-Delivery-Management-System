from pydantic import BaseModel,Field
class Customerregistrationrequest(BaseModel):
    customer_id:int=Field(strict=True,gt=0)
    name:str =Field(pattern=r"^[A-Za-z][A-Za-z ]{2,}$")
    mobile:str=Field(pattern=r"^[0-9]{10}$")
    address:str=Field(pattern=r"^\s*\S.*$")
class AddtoCartrequest(BaseModel)    :
    item_id:int=Field(strict=True,gt=0)
    quantity:int=Field(strict=True,gt=0,le=10)
class RemoveCartrequest (BaseModel):
    item_id:int=Field(strict=True,gt=0)
class Applycouponrequest(BaseModel)    :
    coupon_code:str
class Createorderrequest(BaseModel)    :
    customer_id:int=Field(strict=True,gt=0)
    payment_method:str
class updateorderstatusrequest(BaseModel)    :
    status:str