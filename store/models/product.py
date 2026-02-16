from django.db import models
from .category import Category

class Product(models.Model):
    name = models.CharField(max_length=50)
    price = models.IntegerField(default=0)

    original_price = models.IntegerField(blank=True, null=True)
    stock = models.IntegerField(default=10)

    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    description = models.CharField(max_length=200, blank=True, null=True)
    image = models.ImageField(upload_to="upload/products/")

    
    gst_rate = models.FloatField(default=0.18)

    def save(self, *args, **kwargs):
        
        if not self.original_price or self.original_price <= self.price:
            self.original_price = int(self.price * 1.25)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
