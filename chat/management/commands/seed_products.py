# -*- coding: utf-8 -*-
from django.core.management.base import BaseCommand
from chat.models import Category, Product


class Command(BaseCommand):
    help = 'Seed the database with sample products'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...')
        
        # Create Categories
        categories = [
            ('Electronics', 'phone'),
            ('Fashion', 'shirt'),
            ('Home & Living', 'home'),
            ('Gaming', 'gamepad'),
            ('Accessories', 'watch'),
        ]
        
        cat_objects = {}
        for name, icon in categories:
            cat, created = Category.objects.get_or_create(name=name, defaults={'icon': icon})
            cat_objects[name] = cat
            status = 'Created' if created else 'Exists'
            self.stdout.write(f'  {status}: {name}')

        # Create Products
        products_data = [
            # Electronics
            {'name': 'iPhone 15 Pro Max', 'desc': 'Latest Apple smartphone with A17 Pro chip', 'price': 159900, 'orig': 179900, 'cat': 'Electronics', 'stock': 50, 'rating': 4.8, 'featured': True},
            {'name': 'Samsung Galaxy S24 Ultra', 'desc': '200MP camera, S Pen included', 'price': 134999, 'orig': 149999, 'cat': 'Electronics', 'stock': 35, 'rating': 4.7, 'featured': True},
            {'name': 'MacBook Air M3', 'desc': '15-inch Liquid Retina display, M3 chip', 'price': 134900, 'orig': 154900, 'cat': 'Electronics', 'stock': 20, 'rating': 4.9, 'featured': True},
            {'name': 'Sony WH-1000XM5 Headphones', 'desc': 'Premium noise cancelling headphones', 'price': 29990, 'orig': 34990, 'cat': 'Electronics', 'stock': 100, 'rating': 4.8, 'featured': True},
            {'name': 'iPad Pro 12.9 inch', 'desc': 'M2 chip, Liquid Retina XDR display', 'price': 112900, 'orig': 124900, 'cat': 'Electronics', 'stock': 25, 'rating': 4.7, 'featured': False},
            
            # Fashion
            {'name': 'Premium Cotton T-Shirt', 'desc': 'Comfortable 100% cotton casual wear', 'price': 799, 'orig': 1299, 'cat': 'Fashion', 'stock': 200, 'rating': 4.3, 'featured': True},
            {'name': 'Slim Fit Jeans', 'desc': 'Stretchable denim, modern fit', 'price': 1499, 'orig': 2499, 'cat': 'Fashion', 'stock': 150, 'rating': 4.2, 'featured': False},
            {'name': 'Running Shoes Pro', 'desc': 'Lightweight mesh, cushioned sole', 'price': 3499, 'orig': 5999, 'cat': 'Fashion', 'stock': 80, 'rating': 4.5, 'featured': True},
            
            # Gaming
            {'name': 'PlayStation 5 Console', 'desc': 'Next-gen gaming console with 4K', 'price': 49990, 'orig': 54990, 'cat': 'Gaming', 'stock': 15, 'rating': 4.9, 'featured': True},
            {'name': 'Xbox Series X', 'desc': '4K gaming, 1TB SSD storage', 'price': 49990, 'orig': 54990, 'cat': 'Gaming', 'stock': 20, 'rating': 4.8, 'featured': False},
            {'name': 'Gaming Keyboard RGB', 'desc': 'Mechanical switches, RGB lighting', 'price': 4999, 'orig': 7999, 'cat': 'Gaming', 'stock': 60, 'rating': 4.4, 'featured': False},
            
            # Accessories
            {'name': 'Apple Watch Ultra 2', 'desc': 'Titanium case, precision GPS', 'price': 89900, 'orig': 99900, 'cat': 'Accessories', 'stock': 30, 'rating': 4.8, 'featured': True},
            {'name': 'Leather Wallet Premium', 'desc': 'Genuine leather, RFID protection', 'price': 1299, 'orig': 1999, 'cat': 'Accessories', 'stock': 100, 'rating': 4.3, 'featured': False},
            
            # Home
            {'name': 'Smart LED TV 55 inch', 'desc': '4K Ultra HD, Smart TV with Android', 'price': 42990, 'orig': 54990, 'cat': 'Home & Living', 'stock': 25, 'rating': 4.5, 'featured': True},
            {'name': 'Robot Vacuum Cleaner', 'desc': 'Automatic cleaning, app control', 'price': 24999, 'orig': 34999, 'cat': 'Home & Living', 'stock': 40, 'rating': 4.4, 'featured': False},
        ]
        
        for p in products_data:
            product, created = Product.objects.get_or_create(
                name=p['name'],
                defaults={
                    'description': p['desc'],
                    'price': p['price'],
                    'original_price': p['orig'],
                    'category': cat_objects[p['cat']],
                    'stock': p['stock'],
                    'rating': p['rating'],
                    'is_featured': p['featured'],
                }
            )
            status = 'Created' if created else 'Exists'
            self.stdout.write(f'  {status}: {p["name"]}')
        
        self.stdout.write(self.style.SUCCESS(f'\nDone! {Category.objects.count()} categories, {Product.objects.count()} products'))
