import os, sys
sys.path.append(r'C:\Users\srava\OneDrive\Desktop\Ecomm3')
os.environ.setdefault('DJANGO_SETTINGS_MODULE','shopping.settings')
import django
django.setup()
from store.models.category import Category
print('categories:', list(Category.objects.values_list('id','name')))
