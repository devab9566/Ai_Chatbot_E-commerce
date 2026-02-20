from django.urls import path
from . import views
from . import dashboard_views

urlpatterns = [
    # Chat frontend
    path('', views.home_view, name='home'),
    path('chat/', views.chat_view, name='chat'),
    path('api/cart/add/', views.add_to_cart, name='add_to_cart'),
    path('api/cart/remove/', views.remove_from_cart, name='remove_from_cart'),
    path('api/cart/', views.get_cart, name='get_cart'),
    path('api/products/search/', views.search_products_api, name='search_products'),
    path('api/checkout/', views.checkout_api, name='checkout_api'),
    
    # Dashboard
    path('dashboard/', dashboard_views.dashboard_home, name='dashboard'),
    path('dashboard/orders/', dashboard_views.orders_list, name='dashboard_orders'),
    path('dashboard/orders/<int:order_id>/', dashboard_views.order_detail, name='dashboard_order_detail'),
    path('dashboard/orders/<int:order_id>/update-status/', dashboard_views.update_order_status, name='update_order_status'),
    path('dashboard/customers/', dashboard_views.customers_list, name='dashboard_customers'),
    path('dashboard/customers/<int:customer_id>/', dashboard_views.customer_detail, name='dashboard_customer_detail'),
    path('dashboard/customers/<int:customer_id>/edit/', dashboard_views.customer_edit, name='customer_edit'),
    path('dashboard/customers/<int:customer_id>/delete/', dashboard_views.customer_delete, name='customer_delete'),
    
    path('dashboard/products/', dashboard_views.products_list, name='dashboard_products'),
    path('dashboard/products/create/', dashboard_views.product_create, name='product_create'),
    path('dashboard/products/<int:product_id>/', dashboard_views.product_detail, name='dashboard_product_detail'),
    path('dashboard/products/<int:product_id>/edit/', dashboard_views.product_edit, name='product_edit'),
    path('dashboard/products/<int:product_id>/delete/', dashboard_views.product_delete, name='product_delete'),
    path('dashboard/products/<int:product_id>/restock/', dashboard_views.restock_product, name='restock_product'),
    path('dashboard/stock/', dashboard_views.stock_management, name='dashboard_stock'),
    path('dashboard/analytics/', dashboard_views.analytics, name='dashboard_analytics'),
    path('dashboard/notifications/', dashboard_views.notifications_list, name='dashboard_notifications'),
    path('dashboard/notifications/mark-read/', dashboard_views.mark_notifications_read, name='mark_notifications_read'),
    path('dashboard/api/stats/', dashboard_views.api_stats, name='api_stats'),
]