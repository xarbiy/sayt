"""
Results - Admin panel
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import TestResult, SubjectResult, WeakTopic, DailyActivity


class SubjectResultInline(admin.TabularInline):
    model         = SubjectResult
    extra         = 0
    readonly_fields = ['subject', 'total_questions', 'correct_count',
                       'incorrect_count', 'skipped_count', 'score', 'percentage']
    can_delete    = False


@admin.register(TestResult)
class TestResultAdmin(admin.ModelAdmin):
    list_display  = ['user', 'score_display', 'percentage_display', 'grade_badge',
                     'passed_icon', 'time_formatted', 'created_at']
    list_filter   = ['passed', 'created_at']
    search_fields = ['user__email', 'user__username']
    ordering      = ['-created_at']
    readonly_fields = ['session', 'user', 'total_score', 'max_possible_score',
                       'percentage', 'passed', 'time_spent_seconds', 'created_at']
    inlines       = [SubjectResultInline]
    date_hierarchy = 'created_at'

    def score_display(self, obj):
        return format_html('<b>{}</b> / {}', obj.total_score, obj.max_possible_score)
    score_display.short_description = 'Ball'

    def percentage_display(self, obj):
        color = '#10B981' if obj.percentage >= 70 else '#F59E0B' if obj.percentage >= 40 else '#EF4444'
        return format_html('<span style="color:{};font-weight:bold">{}%</span>', color, obj.percentage)
    percentage_display.short_description = 'Foiz'

    def grade_badge(self, obj):
        colors = {'A': '#10B981', 'B': '#3B82F6', 'C': '#F59E0B', 'D': '#F97316', 'F': '#EF4444'}
        grade = obj.grade
        return format_html(
            '<span style="background:{};color:white;padding:2px 10px;border-radius:12px;font-weight:bold">{}</span>',
            colors.get(grade, '#6B7280'), grade
        )
    grade_badge.short_description = 'Baho'

    def passed_icon(self, obj):
        if obj.passed:
            return format_html('<span style="color:#10B981;font-size:1.3em">✓ O\'tdi</span>')
        return format_html('<span style="color:#EF4444;font-size:1.3em">✗ O\'tmadi</span>')
    passed_icon.short_description = 'Holat'


@admin.register(WeakTopic)
class WeakTopicAdmin(admin.ModelAdmin):
    list_display  = ['user', 'subject', 'topic', 'accuracy_display', 'total_attempts', 'last_attempted']
    list_filter   = ['subject']
    search_fields = ['user__username', 'topic__name']
    ordering      = ['accuracy']

    def accuracy_display(self, obj):
        color = '#10B981' if obj.accuracy >= 70 else '#F59E0B' if obj.accuracy >= 40 else '#EF4444'
        return format_html('<span style="color:{};font-weight:bold">{}%</span>', color, obj.accuracy)
    accuracy_display.short_description = 'Aniqlik'


@admin.register(DailyActivity)
class DailyActivityAdmin(admin.ModelAdmin):
    list_display  = ['user', 'date', 'tests_count', 'questions_count',
                     'correct_count', 'study_minutes', 'best_score']
    list_filter   = ['date']
    search_fields = ['user__username']
    ordering      = ['-date']
    date_hierarchy = 'date'
