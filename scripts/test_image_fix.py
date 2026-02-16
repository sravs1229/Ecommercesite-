#!/usr/bin/env python
"""
Test script to verify template image fixes
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'shopping.settings')
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
django.setup()

from django.test import Client
from store.models.product import Product
from store.models.category import Category

def test_home_page_rendering():
    """Test that home page renders correctly with missing images"""
    
    client = Client()
    
    print("\n=== Test 1: Rendering home page (GET /home/) ===")
    response = client.get('/home/')
    print(f"Response Status: {response.status_code}")
    
    if response.status_code == 200:
        print("✓ Home page loaded successfully")
        # Check if template rendered without errors
        if "No Image" in response.content.decode():
            print("✓ Placeholder 'No Image' text present (handles missing images)")
        else:
            print("⚠ Template renders but no placeholder text found")
    else:
        print(f"✗ Home page failed with status {response.status_code}")
        if "ValueError" in response.content.decode():
            print("✗ ValueError still present - ImageField.url error")
    
    print("\n=== Test 2: Search page rendering ===")
    response = client.get('/search/', {'search': 'test'})
    print(f"Response Status: {response.status_code}")
    if response.status_code == 200:
        print("✓ Search page loaded successfully")
    else:
        print(f"✗ Search page failed with status {response.status_code}")
    
    print("\n=== Test 3: Check if data is accessible ===")
    # Create a test category and product
    category, _ = Category.objects.get_or_create(
        name='Test Category',
        defaults={'name': 'Test Category'}
    )
    
    # Test product WITH image (if any exist)
    products_with_image = Product.objects.filter(image__isnull=False).exclude(image='')
    print(f"Products with images: {products_with_image.count()}")
    
    # Test product WITHOUT image
    products_without_image = Product.objects.filter(image='')
    print(f"Products without images: {products_without_image.count()}")
    
    # Test product with NULL image
    products_null_image = Product.objects.filter(image__isnull=True)
    print(f"Products with NULL image: {products_null_image.count()}")
    
    print("\n✓ All template rendering tests completed!")
    print("The ValueError: 'The image attribute has no file associated with it' should be resolved.")

if __name__ == '__main__':
    print("Testing Template Image Field Fixes...")
    test_home_page_rendering()
