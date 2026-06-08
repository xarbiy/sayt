"""
Accounts - Views
"""

from rest_framework import generics, status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import get_user_model
from django.utils import timezone
from drf_spectacular.utils import extend_schema, OpenApiParameter

from .serializers import (
    CustomTokenObtainPairSerializer,
    UserRegisterSerializer,
    UserProfileSerializer,
    UserPublicSerializer,
    ChangePasswordSerializer,
    LeaderboardSerializer,
)
from .models import UserStats

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """Yangi foydalanuvchi ro'yxatdan o'tishi"""
    serializer_class    = UserRegisterSerializer
    permission_classes  = [permissions.AllowAny]

    @extend_schema(summary="Ro'yxatdan o'tish", tags=['Auth'])
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'message': 'Muvaffaqiyatli ro\'yxatdan o\'tdingiz!',
            'user': UserProfileSerializer(user).data,
            'tokens': {
                'refresh': str(refresh),
                'access':  str(refresh.access_token),
            }
        }, status=status.HTTP_201_CREATED)


class LoginView(TokenObtainPairView):
    """Tizimga kirish — JWT token olish"""
    serializer_class   = CustomTokenObtainPairSerializer
    permission_classes = [permissions.AllowAny]

    @extend_schema(summary="Tizimga kirish", tags=['Auth'])
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


class LogoutView(APIView):
    """Tizimdan chiqish — refresh tokenni blacklistga qo'shish"""
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(summary="Tizimdan chiqish", tags=['Auth'])
    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            return Response({'message': 'Muvaffaqiyatli chiqildi'}, status=status.HTTP_200_OK)
        except Exception:
            return Response({'error': 'Noto\'g\'ri token'}, status=status.HTTP_400_BAD_REQUEST)


class ProfileView(generics.RetrieveUpdateAPIView):
    """O'z profilini ko'rish va tahrirlash"""
    serializer_class   = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(summary="Profil ko'rish/tahrirlash", tags=['Profile'])
    def get_object(self):
        user = self.request.user
        user.last_active = timezone.now()
        user.save(update_fields=['last_active'])
        return user


class ChangePasswordView(APIView):
    """Parolni o'zgartirish"""
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(summary="Parolni o'zgartirish", tags=['Profile'])
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        if not user.check_password(serializer.validated_data['old_password']):
            return Response({'error': 'Eski parol noto\'g\'ri'}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(serializer.validated_data['new_password'])
        user.save()
        return Response({'message': 'Parol muvaffaqiyatli o\'zgartirildi'})


class LeaderboardView(generics.ListAPIView):
    """Eng yuqori ball olgan foydalanuvchilar reytingi"""
    serializer_class   = LeaderboardSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    @extend_schema(summary="Reyting ro'yxati", tags=['Leaderboard'])
    def get_queryset(self):
        return (
            User.objects
            .filter(is_active=True, test_sessions__status='completed')
            .distinct()
            .order_by('-stats__rank')
            .select_related('stats')[:100]
        )


class UserPublicProfileView(generics.RetrieveAPIView):
    """Boshqa foydalanuvchi profilini ko'rish (username bo'yicha)"""
    serializer_class   = UserPublicSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    lookup_field       = 'username'
    queryset           = User.objects.filter(is_active=True)

    @extend_schema(summary="Foydalanuvchi profili (public)", tags=['Profile'])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class DashboardStatsView(APIView):
    """Dashboard uchun statistika"""
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(summary="Dashboard statistikasi", tags=['Dashboard'])
    def get(self, request):
        user = request.user
        recent_sessions = user.test_sessions.filter(
            status='completed'
        ).select_related('config').order_by('-started_at')[:5]

        from apps.tests.serializers import TestSessionListSerializer
        from apps.results.models import WeakTopic

        weak_topics = WeakTopic.objects.filter(
            user=user, accuracy__lt=50
        ).select_related('topic', 'subject').order_by('accuracy')[:5]

        from apps.results.serializers import WeakTopicSerializer

        return Response({
            'overview': {
                'total_tests':    user.total_tests_taken,
                'average_score':  user.average_score,
                'best_score':     user.best_score,
                'rank':           getattr(getattr(user, 'stats', None), 'rank', None),
            },
            'recent_sessions':  TestSessionListSerializer(recent_sessions, many=True).data,
            'weak_topics':      WeakTopicSerializer(weak_topics, many=True).data,
        })
