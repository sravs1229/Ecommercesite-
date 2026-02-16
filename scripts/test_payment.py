import os, sys
sys.path.append(r'C:\Users\srava\OneDrive\Desktop\Ecomm3')
os.environ.setdefault('DJANGO_SETTINGS_MODULE','shopping.settings')
import django
django.setup()

# allow the testserver host so Client POSTs won't trigger DisallowedHost
from django.conf import settings
settings.ALLOWED_HOSTS += ['testserver', 'localhost']

from django.test import Client
from store.models.cart import Cart
from store.models.product import Product

c = Client()
# prepare session
session = c.session
session['email'] = 'test@example.com'
session.save()

# ensure there is at least one cart item
if not Cart.objects.filter(email='test@example.com').exists():
    prod = Product.objects.first()
    if prod:
        Cart.objects.create(email='test@example.com', product=prod, quantity=1)

print('cart items:', list(Cart.objects.filter(email='test@example.com').values_list('product__name','quantity')))

resp = c.get('/payment-options/')
print('GET /payment-options/ status', resp.status_code)

# simulate user selecting COD
resp_off = c.post('/place-offline-order/', {'method': 'Cash on Delivery'})
print('offline order status', resp_off.status_code, resp_off.json())

# clean up by re-adding another item for razorpay test
product = Product.objects.first()
if product:
    Cart.objects.create(email='test@example.com', product=product, quantity=1)

resp = c.get('/create-razorpay-order/')
print('create order status', resp.status_code, resp.json())

resp2 = c.post('/verify-payment/', {'dummy': '1'})
print('verify status', resp2.status_code, resp2.json())
