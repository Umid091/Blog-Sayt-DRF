from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from rest_framework.exceptions import ValidationError
from .models import CustomUser


class SignUpSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)
    conf_password = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = CustomUser
        fields = ['username', 'first_name', 'last_name', 'email', 'password', 'conf_password']

    def validate_username(self, username):
        if len(username) < 6:
            raise ValidationError('Username kamida 6 ta harf bolishi kerak')
        if not username.isalnum():
            raise ValidationError('Username da faqat harf va raqam bolsin')
        if username[0].isdigit():
            raise ValidationError('Username raqam bilan boshlanmasin')
        return username

    def validate(self, data):
        if data['password'] != data['conf_password']:
            raise ValidationError({'password': 'Parollar mos emas!'})
        if ' ' in data['password']:
            raise ValidationError({'password': 'Parolda boshshliq bolmasin!'})
        return data

    def create(self, validated_data):
        validated_data.pop('conf_password')
        user = CustomUser.objects.create_user(**validated_data)
        return user



class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 'bio', 'image', 'created_at']
        read_only_fields = ['id', 'username', 'created_at']



class ProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'bio', 'image']

    def update(self, instance, validated_data):
        instance.first_name = validated_data.get('first_name', instance.first_name)
        instance.last_name = validated_data.get('last_name', instance.last_name)
        instance.bio = validated_data.get('bio', instance.bio)
        instance.image = validated_data.get('image', instance.image)
        instance.save()
        return instance



class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True, required=True)
    new_password = serializers.CharField(write_only=True, required=True)
    conf_password = serializers.CharField(write_only=True, required=True)

    def validate_old_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise ValidationError("Eski parol noto'g'ri!")
        return value

    def validate(self, data):
        if data['new_password'] != data['conf_password']:
            raise ValidationError({'new_password': 'Yangi parollar mos emas!'})
        if data['old_password'] == data['new_password']:
            raise ValidationError({'new_password': 'Yangi parol eski paroldan farq qilsin!'})
        return data

    def save(self, **kwargs):
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.save()
        return user