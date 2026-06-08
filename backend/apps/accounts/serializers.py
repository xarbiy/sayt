"""
Accounts - Serializers
"""

from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth import get_user_model
from .models import UserStats

User = get_user_model()


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """JWT tokenga qo'shimcha ma'lumotlar qo'shish"""

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['username']   = user.username
        token['email']      = user.email
        token['full_name']  = user.get_full_name()
        token['is_premium'] = user.is_premium
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data['user'] = UserPublicSerializer(self.user).data
        return data


class UserRegisterSerializer(serializers.ModelSerializer):
    """Ro'yxatdan o'tish"""
    password  = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, label='Parolni tasdiqlang')

    class Meta:
        model  = User
        fields = ['email', 'username', 'first_name', 'last_name',
                  'password', 'password2', 'region', 'birth_year', 'phone']
        extra_kwargs = {
            'first_name': {'required': True},
            'last_name':  {'required': True},
        }

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({'password2': 'Parollar mos kelmadi'})
        return attrs

    def validate_username(self, value):
        if len(value) < 3:
            raise serializers.ValidationError('Username kamida 3 ta belgi bo\'lishi kerak')
        if not value.isalnum() and '_' not in value:
            raise serializers.ValidationError('Username faqat harf, raqam va _ belgisidan iborat bo\'lishi kerak')
        return value.lower()

    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(**validated_data)
        # Statistika jadvalini avtomatik yaratish
        UserStats.objects.create(user=user)
        return user


class UserPublicSerializer(serializers.ModelSerializer):
    """Umumiy foydalanuvchi ma'lumotlari (boshqalar ko'rishi uchun)"""
    full_name       = serializers.SerializerMethodField()
    total_tests     = serializers.SerializerMethodField()
    average_score   = serializers.SerializerMethodField()
    best_score      = serializers.SerializerMethodField()

    class Meta:
        model  = User
        fields = ['id', 'username', 'full_name', 'avatar', 'region',
                  'total_tests', 'average_score', 'best_score', 'date_joined']

    def get_full_name(self, obj):
        return obj.get_full_name()

    def get_total_tests(self, obj):
        return obj.total_tests_taken

    def get_average_score(self, obj):
        return obj.average_score

    def get_best_score(self, obj):
        return obj.best_score


class UserProfileSerializer(serializers.ModelSerializer):
    """O'z profilini ko'rish/tahrirlash"""
    full_name       = serializers.SerializerMethodField(read_only=True)
    total_tests     = serializers.SerializerMethodField(read_only=True)
    average_score   = serializers.SerializerMethodField(read_only=True)
    best_score      = serializers.SerializerMethodField(read_only=True)
    stats           = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model  = User
        fields = [
            'id', 'email', 'username', 'first_name', 'last_name',
            'full_name', 'avatar', 'region', 'school', 'birth_year', 'phone',
            'target_university', 'target_direction', 'is_premium',
            'date_joined', 'last_active',
            'total_tests', 'average_score', 'best_score', 'stats',
        ]
        read_only_fields = ['id', 'email', 'is_premium', 'date_joined', 'last_active']

    def get_full_name(self, obj):
        return obj.get_full_name()

    def get_total_tests(self, obj):
        return obj.total_tests_taken

    def get_average_score(self, obj):
        return obj.average_score

    def get_best_score(self, obj):
        return obj.best_score

    def get_stats(self, obj):
        try:
            s = obj.stats
            return {
                'total_questions':  s.total_questions,
                'correct_answers':  s.correct_answers,
                'accuracy_percent': s.accuracy_percent,
                'current_streak':   s.current_streak,
                'longest_streak':   s.longest_streak,
                'total_time_spent': s.total_time_spent,
                'rank':             s.rank,
            }
        except UserStats.DoesNotExist:
            return None


class ChangePasswordSerializer(serializers.Serializer):
    old_password  = serializers.CharField(required=True)
    new_password  = serializers.CharField(required=True, validators=[validate_password])
    new_password2 = serializers.CharField(required=True)

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password2']:
            raise serializers.ValidationError({'new_password2': 'Yangi parollar mos kelmadi'})
        return attrs


class LeaderboardSerializer(serializers.ModelSerializer):
    """Reyting uchun"""
    full_name   = serializers.SerializerMethodField()
    best_score  = serializers.SerializerMethodField()
    rank        = serializers.SerializerMethodField()

    class Meta:
        model  = User
        fields = ['id', 'username', 'full_name', 'avatar', 'region', 'best_score', 'rank']

    def get_full_name(self, obj):
        return obj.get_full_name()

    def get_best_score(self, obj):
        return obj.best_score

    def get_rank(self, obj):
        try:
            return obj.stats.rank
        except UserStats.DoesNotExist:
            return None
