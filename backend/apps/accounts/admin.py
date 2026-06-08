"""
Accounts - Admin panel
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html
from .models import User, UserStats


class UserStatsInline(admin.StackedInline):
    model = UserStats
    can_delete = False
    verbose_name = 'Statistika'
    readonly_fields = ['total_questions', 'correct_answers', 'accuracy_percent',
                       'current_streak', 'longest_streak', 'rank', 'updated_at']
    extra = 0


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    inlines = [UserStatsInline]
    list_display  = ['avatar_preview', 'get_full_name', 'email', 'username',
                     'region', 'total_tests_taken', 'average_score', 'is_premium', 'is_active', 'date_joined']
    list_display_links = ['get_full_name', 'email']
    list_filter   = ['is_active', 'is_premium', 'is_staff', 'region']
    search_fields = ['email', 'username', 'first_name', 'last_name']
    ordering      = ['-date_joined']
    readonly_fields = ['date_joined', 'last_active', 'total_tests_taken', 'average_score', 'best_score']

    fieldsets = (
        ('Kirish ma\'lumotlari', {
            'fields': ('email', 'username', 'password')
        }),
        ('Shaxsiy ma\'lumotlar', {
            'fields': ('first_name', 'last_name', 'avatar', 'phone', 'birth_year', 'region', 'school')
        }),
        ('Maqsad', {
            'fields': ('target_university', 'target_direction')
        }),
        ('Statistika', {
            'fields': ('total_tests_taken', 'average_score', 'best_score'),
            'classes': ('collapse',)
        }),
        ('Ruxsatlar', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'is_premium', 'groups', 'user_permissions'),
            'classes': ('collapse',)
        }),
        ('Vaqtlar', {
            'fields': ('date_joined', 'last_active'),
            'classes': ('collapse',)
        }),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'first_name', 'last_name', 'password1', 'password2'),
        }),
    )

    def avatar_preview(self, obj):
        if obj.avatar:
            return format_html('<img src="{}" width="35" height="35" style="border-radius:50%">', obj.avatar.url)
        initials = (obj.first_name[:1] + obj.last_name[:1]).upper()
        return format_html(
            '<div style="width:35px;height:35px;border-radius:50%;background:#3B82F6;'
            'color:white;display:flex;align-items:center;justify-content:center;font-weight:bold">{}</div>',
            initials
        )
    avatar_preview.short_description = ''

    def total_tests_taken(self, obj):
        count = obj.total_tests_taken
        return format_html('<b style="color:#3B82F6">{}</b>', count)
    total_tests_taken.short_description = 'Testlar'

    def average_score(self, obj):
        score = obj.average_score
        color = '#10B981' if score >= 100 else '#F59E0B' if score >= 60 else '#EF4444'
        return format_html('<b style="color:{}">{}</b>', color, score)
    average_score.short_description = "O'rtacha ball"


@admin.register(UserStats)
class UserStatsAdmin(admin.ModelAdmin):
    list_display  = ['user', 'total_questions', 'correct_answers', 'accuracy_percent',
                     'current_streak', 'rank', 'updated_at']
    list_filter   = ['current_streak']
    search_fields = ['user__email', 'user__username']
    ordering      = ['rank']
    readonly_fields = ['updated_at']
