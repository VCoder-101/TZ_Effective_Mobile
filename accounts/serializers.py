from rest_framework import serializers

from accounts.models import User


class RegisterSerializer(serializers.Serializer):
    last_name = serializers.CharField(max_length=100)
    first_name = serializers.CharField(max_length=100)
    middle_name = serializers.CharField(max_length=100, required=False, allow_blank=True)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    password_repeat = serializers.CharField(write_only=True)

    def validate(self, data):
        if data['password'] != data['password_repeat']:
            raise serializers.ValidationError({'password': 'Пароли не совпадают.'})
        if User.objects.filter(email=data['email']).exists():
            raise serializers.ValidationError({'email': 'Пользователь с таким email уже существует.'})
        return data


class ProfileUpdateSerializer(serializers.Serializer):
    last_name = serializers.CharField(max_length=100, required=False)
    first_name = serializers.CharField(max_length=100, required=False)
    middle_name = serializers.CharField(max_length=100, required=False, allow_blank=True)
    email = serializers.EmailField(required=False)

    def validate(self, data):
        email = data.get('email')
        if email:
            current_user = self.context['user']
            if User.objects.filter(email=email).exclude(id=current_user.id).exists():
                raise serializers.ValidationError({'email': 'Этот email уже занят другим пользователем.'})
        return data


class UserSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    last_name = serializers.CharField()
    first_name = serializers.CharField()
    middle_name = serializers.CharField()
    email = serializers.EmailField()
    role = serializers.CharField(source='role.name')
    is_active = serializers.BooleanField()
