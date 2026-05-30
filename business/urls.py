from django.urls import path

from business import views

urlpatterns = [
    path('products/', views.products_list),
    path('products/<int:pk>/', views.product_detail),
    path('products/create/', views.create_product),
    path('orders/', views.orders_list),
    path('orders/<int:pk>/', views.order_detail),
]
