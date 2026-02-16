from django.contrib import admin
from .models.product import Product ##here Product is class name imported from models package
from .models.category import Category ## Category is class name
from .models.customer import Customer
from .models.cart import Cart
from .models.order import OrderDetail



class AdminProduct(admin.ModelAdmin):
    list_display=['id','name','price','category','description'] ## to display these fields in Product panel

class AdminCustomer(admin.ModelAdmin):
    list_display=['id','first_name','last_name','phone','email','password'] ## to display these fields in Customer panel

class AdminCart(admin.ModelAdmin):
    list_display=['id','email','product','image','price'] ## to display these fields in Cart panel

class AdminOreder(admin.ModelAdmin):
    list_display=['id','user','product_name','quantity','price','order_date','payment_method','status']
    list_filter=['payment_method', 'status', 'order_date']
    search_fields=['user','product_name','emi_details']

    




admin.site.register(Category) ## Category is class name
admin.site.register(Product, AdminProduct) ## Product is class name
admin.site.register(Customer,AdminCustomer) ## Customer is class name
admin.site.register(Cart,AdminCart) 
admin.site.register(OrderDetail,AdminOreder)

