import os, sys
sys.path.append(r'C:\Users\srava\OneDrive\Desktop\Ecomm3')
os.environ.setdefault('DJANGO_SETTINGS_MODULE','shopping.settings')
import django
django.setup()
from store.models.product import Product
from store.views import _is_taxable

for p in Product.objects.all()[:10]:
    print(p.name, p.category.name, p.gst_rate, 'taxable?', _is_taxable(p))
