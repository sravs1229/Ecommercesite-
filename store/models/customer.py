from django .db import models

class Customer(models.Model):
    first_name=models.CharField(max_length=50)
    last_name=models.CharField(max_length=50)
    phone=models.CharField(max_length=15)
    email=models.EmailField()
    password=models.CharField(max_length=500)
    created_at=models.DateTimeField(auto_now_add=True)
    address = models.TextField(blank=True, null=True)

    def register(self):
        self.save()
    
    def __str__(self):
        return self.first_name

    def isExists(self):
        return Customer.objects.filter(email=self.email).exists()

    def isPhoneExists(self):
        return Customer.objects.filter(phone=self.phone).exists()


