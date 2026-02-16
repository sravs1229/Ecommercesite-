#!/usr/bin/env python
"""
Test script to verify EMI payment functionality
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'shopping.settings')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
django.setup()

from django.test import Client
from store.models.customer import Customer
from store.models.product import Product
from store.models.category import Category
from store.models.cart import Cart
from store.models.order import OrderDetail

def test_emi_order_creation():
    """Test EMI order creation with different banks and tenors"""
    
    client = Client()
    email = 'emi_tester@test.com'
    
    # Create a customer
    customer, created = Customer.objects.get_or_create(
        email=email,
        defaults={
            'first_name': 'EMI',
            'last_name': 'Tester',
            'password': 'test123',
            'phone': '9999999999',
            'address': '123 EMI Street, Test City'
        }
    )
    
    # Create a category
    category, _ = Category.objects.get_or_create(
        name='Test Electronics',
        defaults={'name': 'Test Electronics'}
    )
    
    # Create a product
    product, _ = Product.objects.get_or_create(
        id=9999,
        defaults={
            'name': 'Test EMI Product',
            'price': 10000,
            'description': 'Test product for EMI',
            'category': category,
            'stock': 10,
            'gst_rate': 0.18
        }
    )
    
    # Add product to cart
    cart_item, _ = Cart.objects.get_or_create(
        email=email,
        product_id=product.id,
        defaults={'quantity': 1}
    )
    
    # Set session
    session = client.session
    session['email'] = email
    session.save()
    
    # Test Case 1: EMI with SBI-6 (6 months, 5% discount)
    print("\n=== Test 1: EMI with SBI-6 (6 months) ===")
    response = client.post('/place-offline-order/', {
        'method': 'EMI',
        'emi_bank': 'SBI-6'
    })
    print(f"Response Status: {response.status_code}")
    data = response.json()
    print(f"Response: {data}")
    
    if data.get('status') == 'success':
        # Check if order was created
        orders = OrderDetail.objects.filter(user=email, payment_method='EMI', emi_details='SBI-6')
        if orders.exists():
            order = orders.first()
            print(f"✓ Order created successfully")
            print(f"  - Payment Method: {order.payment_method}")
            print(f"  - EMI Details: {order.emi_details}")
            print(f"  - Status: {order.status}")
            print(f"  - Product: {order.product_name}")
        else:
            print("✗ Order not found in database")
    else:
        print(f"✗ Order creation failed: {data.get('error')}")
    
    # Clean up
    Cart.objects.filter(email=email).delete()
    
    # Test Case 2: EMI with HDFC-12 (12 months, 8% discount)
    print("\n=== Test 2: EMI with HDFC-12 (12 months) ===")
    
    # Re-add product to cart
    cart_item, _ = Cart.objects.get_or_create(
        email=email,
        product_id=product.id,
        defaults={'quantity': 2}
    )
    
    response = client.post('/place-offline-order/', {
        'method': 'EMI',
        'emi_bank': 'HDFC-12'
    })
    print(f"Response Status: {response.status_code}")
    data = response.json()
    print(f"Response: {data}")
    
    if data.get('status') == 'success':
        orders = OrderDetail.objects.filter(user=email, payment_method='EMI', emi_details='HDFC-12')
        if orders.exists():
            order = orders.first()
            print(f"✓ Order created successfully")
            print(f"  - Payment Method: {order.payment_method}")
            print(f"  - EMI Details: {order.emi_details}")
            print(f"  - Quantity: {order.quantity}")
            print(f"  - Status: {order.status}")
    else:
        print(f"✗ Order creation failed: {data.get('error')}")
    
    # Test Case 3: EMI without emi_bank (should fail)
    print("\n=== Test 3: EMI without bank selection (should fail) ===")
    
    Cart.objects.filter(email=email).delete()
    cart_item, _ = Cart.objects.get_or_create(
        email=email,
        product_id=product.id,
        defaults={'quantity': 1}
    )
    
    response = client.post('/place-offline-order/', {
        'method': 'EMI'
    })
    print(f"Response Status: {response.status_code}")
    data = response.json()
    print(f"Response: {data}")
    
    if data.get('error'):
        print(f"✓ Correctly rejected: {data.get('error')}")
    else:
        print("✗ Should have failed without emi_bank")
    
    # Test Case 4: EMI with Kotak-6
    print("\n=== Test 4: EMI with Kotak-6 ===")
    
    Cart.objects.filter(email=email).delete()
    cart_item, _ = Cart.objects.get_or_create(
        email=email,
        product_id=product.id,
        defaults={'quantity': 1}
    )
    
    response = client.post('/place-offline-order/', {
        'method': 'EMI',
        'emi_bank': 'Kotak-6'
    })
    print(f"Response Status: {response.status_code}")
    data = response.json()
    print(f"Response: {data}")
    
    if data.get('status') == 'success':
        print("✓ Order created successfully")
    else:
        print(f"✗ Order creation failed: {data.get('error')}")
    
    # Summary
    print("\n=== Summary ===")
    all_emi_orders = OrderDetail.objects.filter(payment_method='EMI')
    print(f"Total EMI orders created: {all_emi_orders.count()}")
    
    for i, order in enumerate(all_emi_orders, 1):
        print(f"{i}. {order.product_name} - {order.emi_details} - {order.status}")

if __name__ == '__main__':
    print("Starting EMI Payment Functionality Tests...")
    test_emi_order_creation()
    print("\n✓ All tests completed!")
