from django.db import models


STATUS_CHOICE = (
    ('Accepted','Accepted'),
    ('Packed','Packed'),
    ('On The Way','On The Way'),
    ('Delivered','Delivered'),
    ('Cancel','Cancel'),
)

PAYMENT_METHOD_CHOICES = (
    ('Card', 'Credit/Debit Card'),
    ('UPI', 'UPI'),
    ('Amazon Pay', 'Amazon Pay'),
    ('EMI', 'EMI'),
    ('Cash on Delivery', 'Cash on Delivery'),
    ('Pay Later', 'Pay Later'),
)

class OrderDetail(models.Model):
    user=models.CharField(max_length=250)
    product_name=models.CharField(max_length=250)
    image = models.ImageField(null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    price = models.IntegerField()
    phone = models.CharField(max_length=10, null=True, blank=True)
    status = models.CharField(max_length=50, default='Packed',choices=STATUS_CHOICE)
    order_date = models.DateTimeField(auto_now_add=True)
    payment_method = models.CharField(max_length=50, choices=PAYMENT_METHOD_CHOICES, default='Card', null=True, blank=True)
    emi_details = models.CharField(max_length=100, null=True, blank=True)  # e.g., "SBI-6", "HDFC-12"
    
