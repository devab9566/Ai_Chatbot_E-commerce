from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.db.models import Q
from .models import ChatMessage, Product, Category, Order, OrderItem, CartItem, ChatSession, Customer, StockLog, Notification
import random
import re
import json


def get_or_create_session(request):
    """Get or create a session ID for the user"""
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


def get_chat_context(session_id):
    """Get or create chat context for session"""
    session, _ = ChatSession.objects.get_or_create(session_id=session_id)
    return session


def search_products(query, limit=5):
    """Search products by name or category"""
    products = Product.objects.filter(
        Q(name__icontains=query) | 
        Q(description__icontains=query) |
        Q(category__name__icontains=query)
    ).filter(stock__gt=0)[:limit]
    return products


def format_product_card(product):
    """Format a product as a chat card"""
    discount_badge = f" 🏷️ {product.discount_percent}% OFF" if product.discount_percent > 0 else ""
    stock_status = "✅ In Stock" if product.in_stock else "❌ Out of Stock"
    
    return {
        'type': 'product',
        'id': product.id,
        'name': product.name,
        'price': float(product.price),
        'original_price': float(product.original_price) if product.original_price else None,
        'discount': product.discount_percent,
        'rating': float(product.rating),
        'image': product.image_url or 'https://via.placeholder.com/150',
        'in_stock': product.in_stock,
        'category': product.category.name
    }


def format_order_status(order):
    """Format order status as timeline"""
    return {
        'type': 'order_status',
        'order_id': order.order_id,
        'status': order.status,
        'timeline': order.status_timeline,
        'total': float(order.total_amount),
        'created_at': order.created_at.strftime('%d %b %Y, %I:%M %p'),
        'items': [{'name': item.product.name, 'qty': item.quantity, 'price': float(item.subtotal)} for item in order.items.all()]
    }


def get_cart_summary(session_id):
    """Get cart items for session"""
    items = CartItem.objects.filter(session_id=session_id).select_related('product')
    total = sum(item.subtotal for item in items)
    return {
        'type': 'cart',
        'items': [{'id': item.id, 'name': item.product.name, 'qty': item.quantity, 'price': float(item.subtotal)} for item in items],
        'total': float(total),
        'count': items.count()
    }


def get_bot_response(message, session_id):
    """Generate intelligent bot responses with real data"""
    message_lower = message.lower()
    context = get_chat_context(session_id)
    response_data = {'text': '', 'cards': []}
    
    # Greetings
    if any(word in message_lower for word in ['hello', 'hi', 'hey', 'good morning', 'good evening']):
        responses = [
            "Hello! 👋 Welcome to ShopBot! How can I assist you today?",
            "Hi there! 😊 I'm here to help with all your shopping needs!",
            "Hey! Great to see you! What can I help you find today?"
        ]
        response_data['text'] = random.choice(responses)
        context.last_topic = 'greeting'
        context.save()
        return response_data
    
    # Order tracking - check for order ID pattern
    order_pattern = re.search(r'ORD-[A-Z0-9]+', message.upper())
    if order_pattern or any(word in message_lower for word in ['track', 'where is my order', 'order status']):
        if order_pattern:
            order_id = order_pattern.group()
            try:
                order = Order.objects.get(order_id=order_id)
                response_data['text'] = f"📦 Here's the status of your order **{order_id}**:"
                response_data['cards'].append(format_order_status(order))
                return response_data
            except Order.DoesNotExist:
                response_data['text'] = f"❌ Sorry, I couldn't find order **{order_id}**. Please check the order ID and try again."
                return response_data
        else:
            # Check for orders in this session
            orders = Order.objects.filter(session_id=session_id).order_by('-created_at')[:3]
            if orders.exists():
                response_data['text'] = "📦 Here are your recent orders:"
                for order in orders:
                    response_data['cards'].append(format_order_status(order))
            else:
                response_data['text'] = "📦 To track your order, please provide your order number (e.g., ORD-ABC12345). You can find it in your confirmation email!"
            return response_data
    
    # Product search
    product_keywords = ['show', 'find', 'search', 'looking for', 'want', 'need', 'buy', 'product', 'phone', 'laptop', 'electronics', 'fashion', 'clothes', 'shoes']
    if any(word in message_lower for word in product_keywords):
        # Extract search terms
        search_terms = message_lower
        for word in ['show me', 'find me', 'search for', 'looking for', 'i want', 'i need', 'can you show', 'please show']:
            search_terms = search_terms.replace(word, '')
        search_terms = search_terms.strip()
        
        if search_terms:
            products = search_products(search_terms)
            if products:
                response_data['text'] = f"🛍️ Found {len(products)} products for **'{search_terms}'**:"
                for product in products:
                    response_data['cards'].append(format_product_card(product))
            else:
                # Show popular products instead
                popular = Product.objects.filter(is_featured=True, stock__gt=0)[:4]
                response_data['text'] = f"🔍 No products found for '{search_terms}'. Here are some popular items:"
                for product in popular:
                    response_data['cards'].append(format_product_card(product))
        else:
            # Show categories
            categories = Category.objects.all()
            cat_list = ', '.join([f"{c.icon} {c.name}" for c in categories])
            response_data['text'] = f"🛍️ We have amazing products! Categories: {cat_list}\n\nWhat are you looking for today?"
        
        context.last_topic = 'products'
        context.save()
        return response_data
    
    # Popular/featured products
    if any(word in message_lower for word in ['popular', 'best', 'trending', 'featured', 'recommend']):
        products = Product.objects.filter(is_featured=True, stock__gt=0)[:5]
        if products:
            response_data['text'] = "⭐ Here are our most popular products:"
            for product in products:
                response_data['cards'].append(format_product_card(product))
        else:
            products = Product.objects.filter(stock__gt=0).order_by('-rating')[:5]
            response_data['text'] = "⭐ Here are our top-rated products:"
            for product in products:
                response_data['cards'].append(format_product_card(product))
        return response_data
    
    # Cart operations
    if any(word in message_lower for word in ['cart', 'basket', 'my items']):
        cart = get_cart_summary(session_id)
        if cart['count'] > 0:
            response_data['text'] = f"🛒 Your cart has {cart['count']} item(s):"
            response_data['cards'].append(cart)
        else:
            response_data['text'] = "🛒 Your cart is empty. Browse our products and add items to get started!"
        return response_data
    
    # Checkout / Place order
    if any(word in message_lower for word in ['checkout', 'place order', 'buy now', 'complete order']):
        cart_items = CartItem.objects.filter(session_id=session_id).select_related('product')
        if cart_items.exists():
            # Create order
            total = sum(item.subtotal for item in cart_items)
            order = Order.objects.create(
                session_id=session_id,
                total_amount=total,
                status='confirmed'
            )
            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    quantity=item.quantity,
                    price=item.product.price
                )
                # Reduce stock
                item.product.stock -= item.quantity
                item.product.save()
            
            # Clear cart
            cart_items.delete()
            
            response_data['text'] = f"🎉 Order placed successfully! Your order ID is **{order.order_id}**"
            response_data['cards'].append(format_order_status(order))
        else:
            response_data['text'] = "🛒 Your cart is empty. Add some products first to place an order!"
        return response_data
    
    # Returns & Refunds
    if any(word in message_lower for word in ['return', 'refund', 'exchange', 'money back']):
        response_data['text'] = """↩️ **Our Return Policy:**

• 30-day return window for most items
• Free returns on eligible products  
• Refunds processed within 5-7 business days
• Exchange available for different sizes/colors

Would you like to initiate a return? Just share your order ID!"""
        return response_data
    
    # Payment
    if any(word in message_lower for word in ['payment', 'pay', 'card', 'checkout', 'wallet', 'upi']):
        response_data['text'] = """💳 **Payment Methods:**

• Credit/Debit Cards (Visa, Mastercard, Amex)
• UPI & Digital Wallets (GPay, PhonePe, Paytm)
• Net Banking
• Cash on Delivery
• EMI Options available on orders above ₹3000

Having trouble with payment? Let me know the issue!"""
        return response_data
    
    # Discounts & Offers
    if any(word in message_lower for word in ['discount', 'offer', 'coupon', 'sale', 'deal', 'code']):
        response_data['text'] = """🎉 **Today's Hot Offers:**

🏷️ **SAVE20** - 20% off on first order
🚚 **FREESHIP** - Free shipping on orders above ₹499
⚡ **FLASH50** - Up to 50% off on electronics
👗 **FASHION30** - 30% off on fashion items

Type "apply [CODE]" to add a coupon to your cart!"""
        return response_data
    
    # Help & Support
    if any(word in message_lower for word in ['help', 'support', 'assist', 'problem', 'issue']):
        response_data['text'] = """🆘 **I can help you with:**

1. 📦 Order Status & Tracking
2. ↩️ Returns & Refunds  
3. 💳 Payment Issues
4. 🛍️ Product Information
5. 🛒 Cart & Checkout

What do you need help with?"""
        return response_data
    
    # Thanks
    if any(word in message_lower for word in ['thank', 'thanks', 'appreciate']):
        responses = [
            "You're welcome! 😊 Happy to help! Is there anything else I can assist you with?",
            "Glad I could help! 🌟 Feel free to ask if you have more questions!",
            "My pleasure! 💯 Have a great shopping experience!"
        ]
        response_data['text'] = random.choice(responses)
        return response_data
    
    # Goodbye
    if any(word in message_lower for word in ['bye', 'goodbye', 'see you', 'later']):
        response_data['text'] = "Goodbye! 👋 Thanks for chatting with ShopBot. Have a wonderful day and happy shopping! 🛒"
        return response_data
    
    # Default response
    default_responses = [
        "I appreciate your message! 🤔 Could you please provide more details so I can assist you better?",
        "Thanks for reaching out! I'd love to help. Could you tell me more about what you're looking for?",
        "I'm here to assist! 💬 Try asking about products, orders, returns, or payments."
    ]
    response_data['text'] = random.choice(default_responses)
    return response_data


@ensure_csrf_cookie
def home_view(request):
    """Render the main chat interface"""
    session_id = get_or_create_session(request)
    cart = get_cart_summary(session_id)
    categories = Category.objects.all()
    return render(request, 'chat/index.html', {
        'cart_count': cart['count'],
        'categories': categories
    })


@api_view(['POST'])
def chat_view(request):
    """Handle chat API requests"""
    session_id = get_or_create_session(request)
    user_message = request.data.get('message', '')
    
    if not user_message.strip():
        return Response({"response": {"text": "Please type a message to get started! 😊", "cards": []}})
    
    # Get intelligent bot response with real data
    response_data = get_bot_response(user_message, session_id)
    
    # Save to database
    ChatMessage.objects.create(
        session_id=session_id,
        user_message=user_message,
        bot_response=response_data['text']
    )
    
    return Response({"response": response_data})


@api_view(['POST'])
def add_to_cart(request):
    """Add product to cart"""
    session_id = get_or_create_session(request)
    product_id = request.data.get('product_id')
    quantity = request.data.get('quantity', 1)
    
    try:
        product = Product.objects.get(id=product_id)
        if product.stock < quantity:
            return Response({"success": False, "message": "Not enough stock available"})
        
        cart_item, created = CartItem.objects.get_or_create(
            session_id=session_id,
            product=product,
            defaults={'quantity': quantity}
        )
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
        
        cart = get_cart_summary(session_id)
        return Response({
            "success": True, 
            "message": f"Added {product.name} to cart!",
            "cart": cart
        })
    except Product.DoesNotExist:
        return Response({"success": False, "message": "Product not found"})


@api_view(['POST'])
def remove_from_cart(request):
    """Remove product from cart"""
    session_id = get_or_create_session(request)
    item_id = request.data.get('item_id')
    
    try:
        CartItem.objects.filter(id=item_id, session_id=session_id).delete()
        cart = get_cart_summary(session_id)
        return Response({"success": True, "cart": cart})
    except:
        return Response({"success": False, "message": "Item not found"})


@api_view(['GET'])
def get_cart(request):
    """Get current cart"""
    session_id = get_or_create_session(request)
    cart = get_cart_summary(session_id)
    return Response(cart)


@api_view(['GET'])
def search_products_api(request):
    """Search products API"""
    query = request.GET.get('q', '')
    products = search_products(query, limit=10)
    return Response({
        "products": [format_product_card(p) for p in products]
    })


@api_view(['POST'])
def checkout_api(request):
    """Process checkout with customer details"""
    session_id = get_or_create_session(request)
    
    # Get customer details from request
    name = request.data.get('name', '')
    email = request.data.get('email', '')
    phone = request.data.get('phone', '')
    address = request.data.get('address', '')
    pincode = request.data.get('pincode', '')
    
    if not all([name, email, phone, address, pincode]):
        return Response({'success': False, 'message': 'All fields are required'})
    
    # Get cart items
    cart_items = CartItem.objects.filter(session_id=session_id).select_related('product')
    if not cart_items.exists():
        return Response({'success': False, 'message': 'Your cart is empty'})
    
    # Get or create customer
    customer, created = Customer.objects.get_or_create(
        email=email,
        defaults={
            'name': name,
            'phone': phone,
            'address': address,
            'pincode': pincode,
            'session_id': session_id
        }
    )
    if not created:
        # Update customer details
        customer.name = name
        customer.phone = phone
        customer.address = address
        customer.pincode = pincode
        customer.save()
    
    # Calculate total
    total = sum(item.subtotal for item in cart_items)
    
    # Create order
    order = Order.objects.create(
        session_id=session_id,
        customer=customer,
        customer_name=name,
        customer_email=email,
        customer_phone=phone,
        address=address,
        pincode=pincode,
        total_amount=total,
        status='pending',
        payment_status='pending'
    )
    
    # Create order items and update stock
    for item in cart_items:
        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=item.product.price
        )
        # Log stock change
        old_stock = item.product.stock
        item.product.stock -= item.quantity
        item.product.save()
        
        StockLog.objects.create(
            product=item.product,
            action='sale',
            quantity_change=-item.quantity,
            quantity_before=old_stock,
            quantity_after=item.product.stock,
            notes=f'Order {order.order_id}'
        )
        
        # Check low stock
        if item.product.is_low_stock or item.product.stock == 0:
            Notification.objects.create(
                type='low_stock',
                title=f'Low Stock Alert: {item.product.name}',
                message=f'{item.product.name} has only {item.product.stock} units left',
                link=f'/dashboard/products/{item.product.id}/'
            )
    
    # Update customer stats
    customer.total_orders += 1
    customer.total_spent += total
    customer.save()
    
    # Clear cart
    cart_items.delete()
    
    # Create order notification for dashboard
    Notification.objects.create(
        type='order',
        title=f'New Order: {order.order_id}',
        message=f'Order from {name} for ₹{total}',
        link=f'/dashboard/orders/{order.id}/'
    )
    
    # Mock SMS sending (in production, integrate with Twilio/MSG91 etc.)
    sms_message = f"Thank you for your order! Your Order ID is {order.order_id}. Track your order at our website."
    print(f"[SMS to {phone}]: {sms_message}")  # Log for demo
    
    return Response({
        'success': True,
        'order_id': order.order_id,
        'total': float(total),
        'message': f'Order placed successfully. SMS sent to {phone}'
    })

