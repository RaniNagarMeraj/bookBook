import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

from django.contrib.auth.models import User
from store.models import Vendor, Product

def create_sample_data():
    # Create sample products for Meraj (Accessories)
    meraj_vendor = Vendor.objects.get(shop_name='Meraj Accessories')
    
    accessories = [
        {'name': 'Gold Chain Necklace', 'price': 45.99, 'digital': False},
        {'name': 'Leather Wallet', 'price': 29.99, 'digital': False},
        {'name': 'Silver Watch', 'price': 89.99, 'digital': False},
        {'name': 'Designer Sunglasses', 'price': 35.99, 'digital': False},
        {'name': 'Leather Belt', 'price': 25.99, 'digital': False},
    ]
    
    for item in accessories:
        Product.objects.get_or_create(
            name=item['name'],
            vendor=meraj_vendor,
            defaults=item
        )
    
    # Create sample products for Durani (Textbooks)
    durani_vendor = Vendor.objects.get(shop_name='Durani Textbooks')
    
    textbooks = [
        {'name': 'Python Programming Textbook', 'price': 59.99, 'digital': True},
        {'name': 'Mathematics for Engineers', 'price': 75.50, 'digital': False},
        {'name': 'Physics Study Guide', 'price': 45.00, 'digital': False},
        {'name': 'Chemistry Lab Manual', 'price': 35.25, 'digital': False},
        {'name': 'Computer Science Fundamentals', 'price': 89.99, 'digital': True},
    ]
    
    for item in textbooks:
        Product.objects.get_or_create(
            name=item['name'],
            vendor=durani_vendor,
            defaults=item
        )
    
    print("Sample data created successfully!")

if __name__ == '__main__':
    create_sample_data()
