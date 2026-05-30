from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from access.permissions import authorize, check_permission

MOCK_PRODUCTS = [
    {'id': 1, 'name': 'Товар A', 'owner_id': 1},
    {'id': 2, 'name': 'Товар B', 'owner_id': 2},
]

MOCK_ORDERS = [
    {'id': 1, 'title': 'Заказ #1', 'owner_id': 1},
    {'id': 2, 'title': 'Заказ #2', 'owner_id': 2},
]


@api_view(['GET'])
def products_list(request):
    ok, code, msg = authorize(request, 'products', 'read')
    if not ok:
        return Response({'detail': msg}, status=code)

    # read_all: проверяем, может ли пользователь читать чужой объект
    has_read_all = check_permission(request.user, 'products', 'read', owner_id=0)
    if has_read_all:
        return Response(MOCK_PRODUCTS)
    return Response([p for p in MOCK_PRODUCTS if p['owner_id'] == request.user.id])


@api_view(['GET'])
def product_detail(request, pk):
    product = next((p for p in MOCK_PRODUCTS if p['id'] == pk), None)
    if product is None:
        return Response({'detail': 'Не найдено.'}, status=status.HTTP_404_NOT_FOUND)

    ok, code, msg = authorize(request, 'products', 'read', owner_id=product['owner_id'])
    if not ok:
        return Response({'detail': msg}, status=code)
    return Response(product)


@api_view(['POST'])
def create_product(request):
    ok, code, msg = authorize(request, 'products', 'create')
    if not ok:
        return Response({'detail': msg}, status=code)
    return Response({'detail': 'Продукт создан (mock).'}, status=status.HTTP_201_CREATED)


@api_view(['GET'])
def orders_list(request):
    ok, code, msg = authorize(request, 'orders', 'read')
    if not ok:
        return Response({'detail': msg}, status=code)

    has_read_all = check_permission(request.user, 'orders', 'read', owner_id=0)
    if has_read_all:
        return Response(MOCK_ORDERS)
    return Response([o for o in MOCK_ORDERS if o['owner_id'] == request.user.id])


@api_view(['GET'])
def order_detail(request, pk):
    order = next((o for o in MOCK_ORDERS if o['id'] == pk), None)
    if order is None:
        return Response({'detail': 'Не найдено.'}, status=status.HTTP_404_NOT_FOUND)

    ok, code, msg = authorize(request, 'orders', 'read', owner_id=order['owner_id'])
    if not ok:
        return Response({'detail': msg}, status=code)
    return Response(order)
