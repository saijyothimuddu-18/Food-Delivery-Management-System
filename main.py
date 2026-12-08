from fastapi import FastAPI,Request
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
@app.post("/customer")
def register_customer(req: schemas.Customerregistrationrequest):
    return services.registercustomer(req.customer_id,req.name,req.mobile,req.address)