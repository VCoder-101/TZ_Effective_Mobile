from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from accounts.models import Role, User
from accounts.security import hash_password, verify_password, create_token
from accounts.serializers import RegisterSerializer, UserSerializer, ProfileUpdateSerializer


@api_view(['POST'])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    data = serializer.validated_data
    role, _ = Role.objects.get_or_create(name='user')
    user = User.objects.create(
        last_name=data['last_name'],
        first_name=data['first_name'],
        middle_name=data.get('middle_name', ''),
        email=data['email'],
        password_hash=hash_password(data['password']),
        role=role,
    )
    return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


@api_view(['POST'])
def login(request):
    email = request.data.get('email', '')
    password = request.data.get('password', '')

    user = User.objects.filter(email=email, is_active=True).first()
    if not user or not verify_password(password, user.password_hash):
        return Response({'detail': 'Неверный email или пароль.'}, status=status.HTTP_401_UNAUTHORIZED)

    token = create_token(user.id)
    return Response({'token': token, 'user': UserSerializer(user).data})


@api_view(['POST'])
def logout(request):
    if request.user is None:
        return Response({'detail': 'Не авторизован.'}, status=status.HTTP_401_UNAUTHORIZED)
    return Response({'detail': 'Вы вышли из системы.'})


@api_view(['GET'])
def profile(request):
    if request.user is None:
        return Response({'detail': 'Не авторизован.'}, status=status.HTTP_401_UNAUTHORIZED)
    return Response(UserSerializer(request.user).data)


@api_view(['PATCH'])
def update_profile(request):
    if request.user is None:
        return Response({'detail': 'Не авторизован.'}, status=status.HTTP_401_UNAUTHORIZED)

    serializer = ProfileUpdateSerializer(data=request.data, context={'user': request.user})
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    for field, value in serializer.validated_data.items():
        setattr(request.user, field, value)
    request.user.save()

    return Response(UserSerializer(request.user).data)


@api_view(['DELETE'])
def delete_account(request):
    if request.user is None:
        return Response({'detail': 'Не авторизован.'}, status=status.HTTP_401_UNAUTHORIZED)

    request.user.is_active = False
    request.user.save()
    return Response({'detail': 'Аккаунт деактивирован.'})
