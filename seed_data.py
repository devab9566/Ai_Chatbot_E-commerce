"""
Seed script to populate the database with sample data.
Run with: python manage.py shell < seed_data.py
"""
from chat.models import Category, Product

# Create Categories
categories_data = [
    {'name': 'Electronics', 'icon': '📱'},
    {'name': 'Fashion', 'icon': '👔'},
    {'name': 'Home & Living', 'icon': '🏠'},
    {'name': 'Gaming', 'icon': '🎮'},
    {'name': 'Accessories', 'icon': '⌚'},
]

for cat_data in categories_data:
    Category.objects.get_or_create(name=cat_data['name'], defaults={'icon': cat_data['icon']})

# Get categories
electronics = Category.objects.get(name='Electronics')
fashion = Category.objects.get(name='Fashion')
home = Category.objects.get(name='Home & Living')
gaming = Category.objects.get(name='Gaming')
accessories = Category.objects.get(name='Accessories')

# Create Products
products_data = [
    # Electronics
    {'name': 'iPhone 15 Pro Max', 'description': 'Latest Apple smartphone with A17 Pro chip', 'price': 159900, 'original_price': 179900, 'category': electronics, 'stock': 50, 'rating': 4.8, 'is_featured': True, 'image_url': 'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/iphone-15-pro-max-black-titanium-select?wid=400&hei=400&fmt=png-alpha'},
    {'name': 'Samsung Galaxy S24 Ultra', 'description': '200MP camera, S Pen included', 'price': 134999, 'original_price': 149999, 'category': electronics, 'stock': 35, 'rating': 4.7, 'is_featured': True, 'image_url': 'https://images.samsung.com/is/image/samsung/p6pim/in/2401/gallery/in-galaxy-s24-ultra-sm-s928bzggins-thumb-539572927'},
    {'name': 'MacBook Air M3', 'description': '15-inch Liquid Retina display, M3 chip', 'price': 134900, 'original_price': 154900, 'category': electronics, 'stock': 20, 'rating': 4.9, 'is_featured': True, 'image_url': 'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/macbook-air-midnight-select-20220606?wid=400&hei=400&fmt=jpeg'},
    {'name': 'Sony WH-1000XM5', 'description': 'Premium noise cancelling headphones', 'price': 29990, 'original_price': 34990, 'category': electronics, 'stock': 100, 'rating': 4.8, 'is_featured': True, 'image_url': 'https://m.media-amazon.com/images/I/61vJtKbpTbL._AC_SL1500_.jpg'},
    {'name': 'iPad Pro 12.9"', 'description': 'M2 chip, Liquid Retina XDR', 'price': 112900, 'original_price': 124900, 'category': electronics, 'stock': 25, 'rating': 4.7, 'is_featured': False, 'image_url': 'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/ipad-pro-13-select-wifi-spacegray-202210?wid=400&hei=400&fmt=png-alpha'},
    
    # Fashion
    {'name': 'Premium Cotton T-Shirt', 'description': 'Comfortable 100% cotton casual wear', 'price': 799, 'original_price': 1299, 'category': fashion, 'stock': 200, 'rating': 4.3, 'is_featured': True, 'image_url': 'https://m.media-amazon.com/images/I/71lPAfWTyyL._AC_UL480_FMwebp_QL65_.jpg'},
    {'name': 'Slim Fit Jeans', 'description': 'Stretchable denim, modern fit', 'price': 1499, 'original_price': 2499, 'category': fashion, 'stock': 150, 'rating': 4.2, 'is_featured': False, 'image_url': 'https://m.media-amazon.com/images/I/61Z0AAZW4tL._AC_UL480_FMwebp_QL65_.jpg'},
    {'name': 'Running Shoes Pro', 'description': 'Lightweight mesh, cushioned sole', 'price': 3499, 'original_price': 5999, 'category': fashion, 'stock': 80, 'rating': 4.5, 'is_featured': True, 'image_url': 'https://m.media-amazon.com/images/I/71IHvJnT9RL._AC_UL480_FMwebp_QL65_.jpg'},
    
    # Gaming
    {'name': 'PlayStation 5', 'description': 'Next-gen gaming console', 'price': 49990, 'original_price': 54990, 'category': gaming, 'stock': 15, 'rating': 4.9, 'is_featured': True, 'image_url': 'https://m.media-amazon.com/images/I/41FUV8VS+ML._SL500_.jpg'},
    {'name': 'Xbox Series X', 'description': '4K gaming, 1TB SSD', 'price': 49990, 'original_price': 54990, 'category': gaming, 'stock': 20, 'rating': 4.8, 'is_featured': False, 'image_url': 'https://m.media-amazon.com/images/I/51ojzJk77qL._SL500_.jpg'},
    {'name': 'Gaming Keyboard RGB', 'description': 'Mechanical switches, RGB lighting', 'price': 4999, 'original_price': 7999, 'category': gaming, 'stock': 60, 'rating': 4.4, 'is_featured': False, 'image_url': 'https://m.media-amazon.com/images/I/71aE6bdBcJL._AC_SL1500_.jpg'},
    
    # Accessories
    {'name': 'Apple Watch Ultra 2', 'description': 'Titanium case, precision GPS', 'price': 89900, 'original_price': 99900, 'category': accessories, 'stock': 30, 'rating': 4.8, 'is_featured': True, 'image_url': 'https://store.storeimages.cdn-apple.com/4668/as-images.apple.com/is/MQDY3ref_VW_34FR+watch-49-titanium-702_VW_34FR_WF_CO?wid=400&hei=400&fmt=png-alpha'},
    {'name': 'Leather Wallet Premium', 'description': 'Genuine leather, RFID protection', 'price': 1299, 'original_price': 1999, 'category': accessories, 'stock': 100, 'rating': 4.3, 'is_featured': False, 'image_url': 'https://m.media-amazon.com/images/I/71Fv4dJ6FkL._AC_UL480_FMwebp_QL65_.jpg'},
]

for prod_data in products_data:
    Product.objects.get_or_create(
        name=prod_data['name'],
        defaults={
            'description': prod_data['description'],
            'price': prod_data['price'],
            'original_price': prod_data['original_price'],
            'category': prod_data['category'],
            'stock': prod_data['stock'],
            'rating': prod_data['rating'],
            'is_featured': prod_data['is_featured'],
            'image_url': prod_data['image_url'],
        }
    )

print(f"✅ Created {Category.objects.count()} categories")
print(f"✅ Created {Product.objects.count()} products")
