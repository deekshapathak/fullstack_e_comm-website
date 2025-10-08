from rest_framework.views import APIView
from rest_framework import permissions, status
from rest_framework.response import Response
from django.db import transaction
from .models import CartItem, Order, OrderItem
from .serializers import CartItemSerializer, OrderSerializer
from products.models import Product

class CartView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request):
        qs = CartItem.objects.filter(user=request.user).select_related('product')
        serializer = CartItemSerializer(qs, many=True)
        return Response({'items': serializer.data})

    def post(self, request):
        serializer = CartItemSerializer(data=request.data)
        if serializer.is_valid():
            product = serializer.validated_data['product']
            qty = serializer.validated_data['quantity']
            item, created = CartItem.objects.get_or_create(user=request.user, product=product, defaults={'quantity': qty})
            if not created:
                item.quantity += qty
                item.save()
            return Response({'detail':'added'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request):
        CartItem.objects.filter(user=request.user).delete()
        return Response({'detail':'cart cleared'})

class CheckoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        shipping_address = request.data.get('shipping_address','')
        shipping_phone = request.data.get('shipping_phone','')
        items = CartItem.objects.select_related('product').filter(user=request.user).select_for_update()
        if not items.exists():
            return Response({'detail':'cart empty'}, status=status.HTTP_400_BAD_REQUEST)
        order = Order.objects.create(user=request.user, shipping_address=shipping_address, shipping_phone=shipping_phone)
        total = 0
        for it in items:
            product = it.product
            if product.stock < it.quantity:
                transaction.set_rollback(True)
                return Response({'detail':f'Not enough stock for {product.name}'}, status=status.HTTP_400_BAD_REQUEST)
            product.stock -= it.quantity
            product.save()
            OrderItem.objects.create(order=order, product=product, quantity=it.quantity, price=product.price)
            total += it.quantity * product.price
        order.total_price = total
        order.save()
        items.delete()
        return Response({'detail':'order placed','order_id':order.id}, status=status.HTTP_201_CREATED)

class MyOrdersView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request):
        qs = Order.objects.filter(user=request.user).prefetch_related('items__product')
        serializer = OrderSerializer(qs, many=True)
        return Response(serializer.data)

class AdminOrdersView(APIView):
    permission_classes = [permissions.IsAdminUser]
    def get(self, request):
        qs = Order.objects.select_related('user').prefetch_related('items__product').all()
        serializer = OrderSerializer(qs, many=True)
        return Response(serializer.data)
