from django.shortcuts import render

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import UpdateAPIView
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from django.contrib.auth import authenticate

from .models import CustomUser
from .serializers import (SignUpSerializer,ProfileSerializer,ProfileUpdateSerializer,ChangePasswordSerializer)



class SignUpView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = SignUpSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save()

        return Response({
            'status': status.HTTP_201_CREATED,
            'message': f"{user.username} muvaffaqiyatli ro'yxatdan o'tdingiz",
            })



class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')

        if not username or not password:
            return Response({
                'status': status.HTTP_400_BAD_REQUEST,
                'message': 'Username va parol kiritilsin..'
            }, status=status.HTTP_400_BAD_REQUEST)

        user = authenticate(username=username, password=password)

        if not user:
            return Response({
                'status': status.HTTP_401_UNAUTHORIZED,
                'message': "Username yoki parol noto'g'ri!"
            }, status=status.HTTP_401_UNAUTHORIZED)

        refresh = RefreshToken.for_user(user)

        return Response({
            'status': status.HTTP_200_OK,
            'message': 'Muvaffaqiyatli kirdingiz!',
            'access': str(refresh.access_token),
            'refresh': str(refresh)
        }, status=status.HTTP_200_OK)




class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')

            if not refresh_token:
                return Response({
                    'status': status.HTTP_400_BAD_REQUEST,
                    'message': 'Refresh token yuborilmadi!'
                }, status=status.HTTP_400_BAD_REQUEST)

            token = RefreshToken(refresh_token)
            token.blacklist()

            return Response({
                'status': status.HTTP_200_OK,
                'message': "Muvaffaqiyatli chiqdingiz!"
            }, status=status.HTTP_200_OK)

        except TokenError:
            return Response({
                'status': status.HTTP_400_BAD_REQUEST,
                'message': "Token yaroqsiz yoki muddati o'tgan!"
            }, status=status.HTTP_400_BAD_REQUEST)


class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        serializer = ProfileSerializer(user)

        return Response({
            'status': status.HTTP_200_OK,
            'user': serializer.data
        }, status=status.HTTP_200_OK)


class ProfileUpdateView(UpdateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ProfileUpdateSerializer

    def get_object(self):
        return self.request.user

    def update(self, request, *args, **kwargs):
        instance = self.get_object()

        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({
            'status': status.HTTP_200_OK,
            'message': "Profil muvaffaqiyatli yangilandi!",
            'user': serializer.data
        }, status=status.HTTP_200_OK)


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()

        refresh = RefreshToken.for_user(request.user)

        return Response({
            'status': status.HTTP_200_OK,
            "message": "Parol muvaffaqiyatli o'zgartirildi .",
            "access": str(refresh.access_token),
            "refresh": str(refresh)
        }, status=status.HTTP_200_OK)


class TokenRefreshView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        refresh_token = request.data.get('refresh')

        if not refresh_token:
            return Response({
                'status': status.HTTP_400_BAD_REQUEST,
                'message': 'Refresh token yuborilmadi!'
            })

        try:
            refresh = RefreshToken(refresh_token)

            return Response({
                'status': status.HTTP_200_OK,
                'message': 'Token muvaffaqiyatli yangilandi!',
                'access': str(refresh.access_token)
            })

        except TokenError:
            return Response({
                'status': status.HTTP_401_UNAUTHORIZED,
                'message': "Refresh token yaroqsiz yoki muddati o'tgan!"
            })