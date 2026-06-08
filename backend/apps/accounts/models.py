"""
Accounts App - Foydalanuvchi modellari
Custom User model + Profile
"""

from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class UserManager(BaseUserManager):
    """Custom user manager"""

    def create_user(self, email, username, password=None, **extra_fields):
        if not email:
            raise ValueError(_('Email majburiy'))
        if not username:
            raise ValueError(_('Username majburiy'))
        email = self.normalize_email(email)
        user = self.model(email=email, username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        return self.create_user(email, username, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom User modeli.
    Email orqali autentifikatsiya.
    """

    class Region(models.TextChoices):
        TASHKENT_CITY   = 'tashkent_city',   'Toshkent shahri'
        TASHKENT        = 'tashkent',         'Toshkent viloyati'
        ANDIJAN         = 'andijan',          'Andijon'
        FERGANA         = 'fergana',          'Farg\'ona'
        NAMANGAN        = 'namangan',         'Namangan'
        SAMARKAND       = 'samarkand',        'Samarqand'
        BUKHARA         = 'bukhara',          'Buxoro'
        KASHKADARYA     = 'kashkadarya',      'Qashqadaryo'
        SURKHANDARYA    = 'surkhandarya',     'Surxondaryo'
        SYRDARYA        = 'syrdarya',         'Sirdaryo'
        JIZZAKH         = 'jizzakh',          'Jizzax'
        NAVOI           = 'navoi',            'Navoiy'
        KHOREZM         = 'khorezm',          'Xorazm'
        KARAKALPAKSTAN  = 'karakalpakstan',   'Qoraqalpog\'iston'

    # Asosiy ma'lumotlar
    email       = models.EmailField(_('Email'), unique=True, db_index=True)
    username    = models.CharField(_('Foydalanuvchi nomi'), max_length=50, unique=True)
    first_name  = models.CharField(_('Ism'), max_length=50)
    last_name   = models.CharField(_('Familiya'), max_length=50)

    # Profil ma'lumotlari
    avatar      = models.ImageField(_('Rasm'), upload_to='avatars/', null=True, blank=True)
    region      = models.CharField(_('Viloyat'), max_length=20, choices=Region.choices, null=True, blank=True)
    school      = models.CharField(_('Maktab/Kollej'), max_length=200, null=True, blank=True)
    birth_year  = models.PositiveSmallIntegerField(_('Tug\'ilgan yil'), null=True, blank=True)
    phone       = models.CharField(_('Telefon'), max_length=15, null=True, blank=True)

    # Maqsad yo\'nalish
    target_university   = models.CharField(_('Maqsad universitet'), max_length=200, null=True, blank=True)
    target_direction    = models.CharField(_('Maqsad yo\'nalish'), max_length=200, null=True, blank=True)

    # Ruxsatlar
    is_active       = models.BooleanField(default=True)
    is_staff        = models.BooleanField(default=False)
    is_premium      = models.BooleanField(default=False)  # Kelajakda premium funksiya

    # Vaqtlar
    date_joined     = models.DateTimeField(default=timezone.now)
    last_active     = models.DateTimeField(null=True, blank=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    class Meta:
        verbose_name = 'Foydalanuvchi'
        verbose_name_plural = 'Foydalanuvchilar'
        ordering = ['-date_joined']

    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip()

    def get_short_name(self):
        return self.first_name

    @property
    def total_tests_taken(self):
        return self.test_sessions.filter(status='completed').count()

    @property
    def average_score(self):
        completed = self.test_sessions.filter(status='completed')
        if not completed.exists():
            return 0
        total = sum(s.total_score for s in completed)
        return round(total / completed.count(), 1)

    @property
    def best_score(self):
        completed = self.test_sessions.filter(status='completed')
        if not completed.exists():
            return 0
        return completed.order_by('-total_score').first().total_score


class UserStats(models.Model):
    """
    Foydalanuvchi statistikasi — alohida jadval (performance uchun)
    """
    user                = models.OneToOneField(User, on_delete=models.CASCADE, related_name='stats')
    total_questions     = models.PositiveIntegerField(default=0)
    correct_answers     = models.PositiveIntegerField(default=0)
    total_time_spent    = models.PositiveIntegerField(default=0, help_text='Daqiqalarda')
    current_streak      = models.PositiveSmallIntegerField(default=0, help_text='Ketma-ket kunlar')
    longest_streak      = models.PositiveSmallIntegerField(default=0)
    last_study_date     = models.DateField(null=True, blank=True)
    rank                = models.PositiveIntegerField(null=True, blank=True, db_index=True)
    updated_at          = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Foydalanuvchi statistikasi'
        verbose_name_plural = 'Foydalanuvchilar statistikasi'

    def __str__(self):
        return f"{self.user.get_full_name()} statistikasi"

    @property
    def accuracy_percent(self):
        if self.total_questions == 0:
            return 0
        return round((self.correct_answers / self.total_questions) * 100, 1)
