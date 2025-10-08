from django.urls import path
from .views import CartView, CheckoutView, MyOrdersView, AdminOrdersView

urlpatterns = [
    path('cart/', CartView.as_view(), name='api-cart'),
    path('checkout/', CheckoutView.as_view(), name='api-checkout'),
    path('my-orders/', MyOrdersView.as_view(), name='api-my-orders'),
    path('admin-orders/', AdminOrdersView.as_view(), name='api-admin-orders'),
]
