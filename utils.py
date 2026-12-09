def line_total(unitprice,quantity):
    return round(unitprice*quantity,2)
def calculate_subtotal(cart_details):
    list_total=[line_total(c["price"],c["quantity"]) for c in cart_details]
    return sum(list_total)