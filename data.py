import models
Restarunts={101:models.Restaurant(101,"Spice Kitchen","Indian",True),
           102: models.Restaurant(102,"Pizza Corner","Italian",True),
           103: models.Restaurant(103,"Green Bowl","Healthy",False)}
MenuItems={1001: models.MenuItem(1001,101,"Chicken Biryani",220,"Non-veg" ,True),
           1002: models.MenuItem(1002,101,"Paneer Biryani",180,"Veg" ,True),
           1003: models.MenuItem(1003,101,"Gulab Jamun",60,"Veg" ,True),
           2001: models.MenuItem(2001,102,"Margherita Pizza",250,"Veg" ,True),
           2002: models.MenuItem(2002,102,"Garlic Bread",120,"Veg" ,True),
           2003: models.MenuItem(2003,102,"Chicken Pizza",320,"Non-veg" ,True),
           3001: models.MenuItem(3001,103,"Veg Salad",150,"Veg" ,True)
           }
Customers={}
Orders={}
Carts={}