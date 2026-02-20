from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.db.models import Sum, Count, Avg, F
from django.db.models.functions import TruncDate, TruncMonth
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from datetime import timedelta
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import (
    Product, Category, Order, OrderItem, Customer, 
    StockLog, ChatMessage, Notification
)
import json


def get_dashboard_context():
    """Common dashboard context data"""
    unread_notifications = Notification.objects.filter(is_read=False).count()
    recent_notifications = Notification.objects.filter(is_read=False)[:5]
    return {
        'unread_notifications': unread_notifications,
        'recent_notifications': recent_notifications,
    }


@staff_member_required
def dashboard_home(request):
    """Dashboard home with stats overview"""
    today = timezone.now().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    # Key metrics
    total_orders = Order.objects.count()
    today_orders = Order.objects.filter(created_at__date=today).count()
    pending_orders = Order.objects.filter(status__in=['pending', 'confirmed', 'processing']).count()
    
    total_revenue = Order.objects.filter(status='delivered').aggregate(
        total=Sum('total_amount'))['total'] or 0
    
    today_revenue = Order.objects.filter(
        created_at__date=today, status='delivered'
    ).aggregate(total=Sum('total_amount'))['total'] or 0
    
    total_customers = Customer.objects.count()
    new_customers_week = Customer.objects.filter(created_at__date__gte=week_ago).count()
    
    total_products = Product.objects.count()
    low_stock_products = Product.objects.filter(
        stock__lte=F('low_stock_threshold'), stock__gt=0
    ).count()
    out_of_stock = Product.objects.filter(stock=0).count()
    
    # Recent orders
    recent_orders = Order.objects.select_related('customer')[:10]
    
    # Low stock alerts
    low_stock_items = Product.objects.filter(
        stock__lte=F('low_stock_threshold')
    ).order_by('stock')[:5]
    
    # Sales chart data (last 7 days)
    sales_data = Order.objects.filter(
        created_at__date__gte=week_ago,
        status='delivered'
    ).annotate(
        date=TruncDate('created_at')
    ).values('date').annotate(
        total=Sum('total_amount'),
        count=Count('id')
    ).order_by('date')
    
    context = {
        **get_dashboard_context(),
        'total_orders': total_orders,
        'today_orders': today_orders,
        'pending_orders': pending_orders,
        'total_revenue': total_revenue,
        'today_revenue': today_revenue,
        'total_customers': total_customers,
        'new_customers_week': new_customers_week,
        'total_products': total_products,
        'low_stock_products': low_stock_products,
        'out_of_stock': out_of_stock,
        'recent_orders': recent_orders,
        'low_stock_items': low_stock_items,
        'sales_data': list(sales_data),
    }
    return render(request, 'chat/dashboard/home.html', context)


@staff_member_required
def orders_list(request):
    """List all orders with filtering"""
    status_filter = request.GET.get('status', '')
    search = request.GET.get('search', '')
    
    orders = Order.objects.select_related('customer').prefetch_related('items__product')
    
    if status_filter:
        orders = orders.filter(status=status_filter)
    if search:
        orders = orders.filter(order_id__icontains=search)
    
    context = {
        **get_dashboard_context(),
        'orders': orders[:50],
        'status_filter': status_filter,
        'search': search,
        'status_choices': Order.STATUS_CHOICES,
    }
    return render(request, 'chat/dashboard/orders.html', context)


@staff_member_required
def order_detail(request, order_id):
    """Single order detail view"""
    order = get_object_or_404(Order.objects.prefetch_related('items__product'), id=order_id)
    context = {
        **get_dashboard_context(),
        'order': order,
        'status_choices': Order.STATUS_CHOICES,
    }
    return render(request, 'chat/dashboard/order_detail.html', context)


@api_view(['POST'])
def update_order_status(request, order_id):
    """Update order status via AJAX"""
    order = get_object_or_404(Order, id=order_id)
    new_status = request.data.get('status')
    
    if new_status in dict(Order.STATUS_CHOICES):
        old_status = order.status
        order.status = new_status
        order.save()
        
        # Create notification
        Notification.objects.create(
            type='order',
            title=f'Order {order.order_id} Status Updated',
            message=f'Status changed from {old_status} to {new_status}',
            link=f'/dashboard/orders/{order.id}/'
        )
        
        return Response({
            'success': True,
            'order_id': order.order_id,
            'new_status': new_status,
            'timeline': order.status_timeline
        })
    return Response({'success': False, 'message': 'Invalid status'})


@staff_member_required
def customers_list(request):
    """List all customers"""
    search = request.GET.get('search', '')
    
    customers = Customer.objects.annotate(
        order_count=Count('orders'),
        spent=Sum('orders__total_amount')
    )
    
    if search:
        customers = customers.filter(name__icontains=search) | customers.filter(email__icontains=search)
    
    context = {
        **get_dashboard_context(),
        'customers': customers[:50],
        'search': search,
    }
    return render(request, 'chat/dashboard/customers.html', context)


@staff_member_required
def customer_detail(request, customer_id):
    """Single customer detail"""
    customer = get_object_or_404(Customer, id=customer_id)
    orders = customer.orders.prefetch_related('items__product')[:20]
    
    context = {
        **get_dashboard_context(),
        'customer': customer,
        'orders': orders,
    }
    return render(request, 'chat/dashboard/customer_detail.html', context)


@api_view(['POST'])
@staff_member_required
def customer_edit(request, customer_id):
    """Edit customer details"""
    try:
        customer = get_object_or_404(Customer, id=customer_id)
        data = request.data
        
        customer.name = data.get('name', customer.name)
        customer.email = data.get('email', customer.email)
        customer.phone = data.get('phone', customer.phone)
        customer.address = data.get('address', customer.address)
        customer.pincode = data.get('pincode', customer.pincode)
        
        customer.save()
        return Response({'success': True, 'message': 'Customer updated successfully'})
    except Exception as e:
        return Response({'success': False, 'message': str(e)})


@api_view(['POST'])
@staff_member_required
def customer_delete(request, customer_id):
    """Delete a customer"""
    try:
        customer = get_object_or_404(Customer, id=customer_id)
        customer.delete()
        return Response({'success': True, 'message': 'Customer deleted successfully'})
    except Exception as e:
        return Response({'success': False, 'message': str(e)})


@staff_member_required
def products_list(request):
    """List all products"""
    category_filter = request.GET.get('category', '')
    stock_filter = request.GET.get('stock', '')
    search = request.GET.get('search', '')
    
    products = Product.objects.select_related('category')
    
    if category_filter:
        products = products.filter(category_id=category_filter)
    if stock_filter == 'low':
        products = products.filter(stock__lte=F('low_stock_threshold'), stock__gt=0)
    elif stock_filter == 'out':
        products = products.filter(stock=0)
    if search:
        products = products.filter(name__icontains=search)
    
    categories = Category.objects.all()
    
    context = {
        **get_dashboard_context(),
        'products': products[:50],
        'categories': categories,
        'category_filter': category_filter,
        'stock_filter': stock_filter,
        'search': search,
    }
    return render(request, 'chat/dashboard/products.html', context)


@staff_member_required
def product_detail(request, product_id):
    """Single product detail with stock history"""
    product = get_object_or_404(Product, id=product_id)
    stock_logs = product.stock_logs.all()[:20]
    
    context = {
        **get_dashboard_context(),
        'product': product,
        'stock_logs': stock_logs,
    }
    return render(request, 'chat/dashboard/product_detail.html', context)


@api_view(['POST'])
def restock_product(request, product_id):
    """Restock a product"""
    product = get_object_or_404(Product, id=product_id)
    quantity = int(request.data.get('quantity', 0))
    notes = request.data.get('notes', '')
    
    if quantity > 0:
        old_stock = product.stock
        product.stock += quantity
        product.save()
        
        # Log the restock
        StockLog.objects.create(
            product=product,
            action='restock',
            quantity_change=quantity,
            quantity_before=old_stock,
            quantity_after=product.stock,
            notes=notes
        )
        
        return Response({
            'success': True,
            'product_name': product.name,
            'new_stock': product.stock,
        })
    return Response({'success': False, 'message': 'Invalid quantity'})


@api_view(['POST'])
@staff_member_required
def product_create(request):
    """Create a new product"""
    try:
        data = request.data
        category_id = data.get('category')
        category = Category.objects.get(id=category_id) if category_id else None
        
        product = Product.objects.create(
            name=data.get('name'),
            description=data.get('description', ''),
            price=data.get('price'),
            original_price=data.get('original_price'),
            category=category,
            stock=data.get('stock', 0),
            rating=data.get('rating', 0.0),
            is_active=data.get('is_active', True) == 'true',
            low_stock_threshold=data.get('low_stock_threshold', 10)
        )
        
        # Handle Image Upload
        if 'image' in request.FILES:
            product.image = request.FILES['image']
        elif 'image' in data: # Handle URL fallback if needed, or ignore
             product.image_url = data.get('image')
             
        product.save()
        return Response({'success': True, 'message': 'Product created successfully'})
    except Exception as e:
        return Response({'success': False, 'message': str(e)})


@api_view(['POST'])
@staff_member_required
def product_edit(request, product_id):
    """Edit an existing product"""
    try:
        product = get_object_or_404(Product, id=product_id)
        data = request.data
        
        category_id = data.get('category')
        if category_id:
            product.category = Category.objects.get(id=category_id)
            
        product.name = data.get('name', product.name)
        product.description = data.get('description', product.description)
        product.price = data.get('price', product.price)
        product.original_price = data.get('original_price', product.original_price)
        product.stock = data.get('stock', product.stock)
        product.rating = data.get('rating', product.rating)
        product.is_active = data.get('is_active', str(product.is_active)) == 'true'
        product.low_stock_threshold = data.get('low_stock_threshold', product.low_stock_threshold)
        
        # Handle Image Upload
        if 'image' in request.FILES:
             product.image = request.FILES['image']
        elif 'image' in data and not isinstance(data['image'], str): # If it's not a string URL, and not in FILES?
             pass # Logic to handle clear?
             
        # Fallback for image_url if passed as string (legacy)
        if 'image' in data and isinstance(data['image'], str) and data['image'].startswith('http'):
            product.image_url = data['image']
        
        product.save()
        return Response({'success': True, 'message': 'Product updated successfully'})
    except Exception as e:
        return Response({'success': False, 'message': str(e)})


@api_view(['POST'])
@staff_member_required
def product_delete(request, product_id):
    """Delete a product"""
    try:
        product = get_object_or_404(Product, id=product_id)
        product.delete()
        return Response({'success': True, 'message': 'Product deleted successfully'})
    except Exception as e:
        return Response({'success': False, 'message': str(e)})


@staff_member_required
def stock_management(request):
    """Stock management overview"""
    low_stock = Product.objects.filter(
        stock__lte=F('low_stock_threshold'), stock__gt=0
    ).select_related('category')
    
    out_of_stock = Product.objects.filter(stock=0).select_related('category')
    
    recent_logs = StockLog.objects.select_related('product')[:30]
    
    context = {
        **get_dashboard_context(),
        'low_stock': low_stock,
        'out_of_stock': out_of_stock,
        'recent_logs': recent_logs,
    }
    return render(request, 'chat/dashboard/stock.html', context)


@staff_member_required
def analytics(request):
    """Analytics and reports"""
    today = timezone.now().date()
    month_ago = today - timedelta(days=30)
    
    # Monthly sales
    monthly_sales = Order.objects.filter(
        created_at__date__gte=month_ago,
        status='delivered'
    ).annotate(
        date=TruncDate('created_at')
    ).values('date').annotate(
        total=Sum('total_amount'),
        count=Count('id')
    ).order_by('date')
    
    # Top products
    top_products = OrderItem.objects.values(
        'product__name'
    ).annotate(
        total_sold=Sum('quantity'),
        revenue=Sum(F('price') * F('quantity'))
    ).order_by('-total_sold')[:10]
    
    # Orders by status
    status_breakdown = Order.objects.values('status').annotate(
        count=Count('id')
    )
    
    # Category performance
    category_sales = OrderItem.objects.values(
        'product__category__name'
    ).annotate(
        total=Sum(F('price') * F('quantity'))
    ).order_by('-total')[:5]
    
    context = {
        **get_dashboard_context(),
        'monthly_sales': list(monthly_sales),
        'top_products': list(top_products),
        'status_breakdown': list(status_breakdown),
        'category_sales': list(category_sales),
    }
    return render(request, 'chat/dashboard/analytics.html', context)


@staff_member_required
def notifications_list(request):
    """All notifications"""
    notifications = Notification.objects.all()[:50]
    context = {
        **get_dashboard_context(),
        'all_notifications': notifications,
    }
    return render(request, 'chat/dashboard/notifications.html', context)


@api_view(['POST'])
def mark_notifications_read(request):
    """Mark notifications as read"""
    notification_ids = request.data.get('ids', [])
    if notification_ids:
        Notification.objects.filter(id__in=notification_ids).update(is_read=True)
    else:
        Notification.objects.filter(is_read=False).update(is_read=True)
    return Response({'success': True})


@api_view(['GET'])
def api_stats(request):
    """Real-time stats API for dashboard"""
    today = timezone.now().date()
    
    return Response({
        'pending_orders': Order.objects.filter(status__in=['pending', 'confirmed', 'processing']).count(),
        'today_orders': Order.objects.filter(created_at__date=today).count(),
        'today_revenue': float(Order.objects.filter(created_at__date=today, status='delivered').aggregate(
            total=Sum('total_amount'))['total'] or 0),
        'low_stock_count': Product.objects.filter(stock__lte=F('low_stock_threshold')).count(),
        'unread_notifications': Notification.objects.filter(is_read=False).count(),
    })
