"""
Tests - Admin panel
"""

from django.contrib import admin
from django.utils.html import format_html
from .models import ExamConfig, ExamConfigSubject, TestSession, TestAnswer


class ExamConfigSubjectInline(admin.TabularInline):
    model   = ExamConfigSubject
    extra   = 1
    fields  = ['subject', 'question_count', 'is_mandatory']


@admin.register(ExamConfig)
class ExamConfigAdmin(admin.ModelAdmin):
    list_display  = ['name', 'exam_type', 'duration_minutes', 'is_active']
    list_filter   = ['exam_type', 'is_active']
    search_fields = ['name']
    inlines       = [ExamConfigSubjectInline]


class TestAnswerInline(admin.TabularInline):
    model         = TestAnswer
    extra         = 0
    readonly_fields = ['question', 'selected_option', 'is_correct', 'time_spent_seconds']
    can_delete    = False
    max_num       = 0
    show_change_link = True

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('question', 'selected_option')


@admin.register(TestSession)
class TestSessionAdmin(admin.ModelAdmin):
    list_display    = ['user', 'mode_display', 'status_badge', 'score_display',
                       'total_questions', 'time_display', 'started_at']
    list_filter     = ['mode', 'status', 'is_real_exam_mode']
    search_fields   = ['user__email', 'user__username']
    ordering        = ['-started_at']
    readonly_fields = ['started_at', 'finished_at', 'time_spent_seconds',
                       'total_questions', 'correct_count', 'incorrect_count',
                       'skipped_count', 'total_score', 'percentage']
    date_hierarchy  = 'started_at'
    list_per_page   = 30
    inlines         = [TestAnswerInline]

    fieldsets = (
        ('Asosiy', {
            'fields': ('user', 'mode', 'status', 'config', 'is_real_exam_mode')
        }),
        ('Vaqt', {
            'fields': ('started_at', 'finished_at', 'duration_minutes', 'time_spent_seconds')
        }),
        ('Natija', {
            'fields': ('total_questions', 'correct_count', 'incorrect_count',
                       'skipped_count', 'total_score', 'max_possible_score', 'percentage')
        }),
    )

    def mode_display(self, obj):
        icons = {
            'real_exam': '🏆',
            'practice':  '📝',
            'retry':     '🔄',
            'subject':   '📚',
        }
        return f"{icons.get(obj.mode, '📄')} {obj.get_mode_display()}"
    mode_display.short_description = 'Rejim'

    def status_badge(self, obj):
        colors = {
            'in_progress': '#F59E0B',
            'completed':   '#10B981',
            'abandoned':   '#6B7280',
            'timed_out':   '#EF4444',
        }
        labels = {
            'in_progress': 'Jarayonda',
            'completed':   'Yakunlangan',
            'abandoned':   'Tark etilgan',
            'timed_out':   'Vaqt tugagan',
        }
        color = colors.get(obj.status, '#6B7280')
        label = labels.get(obj.status, obj.status)
        return format_html(
            '<span style="background:{};color:white;padding:2px 8px;border-radius:12px;font-size:11px">{}</span>',
            color, label
        )
    status_badge.short_description = 'Holat'

    def score_display(self, obj):
        color = '#10B981' if obj.total_score >= 126 else '#F59E0B' if obj.total_score >= 80 else '#EF4444'
        return format_html(
            '<b style="color:{}">{}</b> / {}',
            color, obj.total_score, obj.max_possible_score
        )
    score_display.short_description = 'Ball'

    def time_display(self, obj):
        if obj.time_spent_seconds:
            m, s = divmod(obj.time_spent_seconds, 60)
            return f"{m}:{s:02d}"
        return '-'
    time_display.short_description = 'Vaqt'


@admin.register(TestAnswer)
class TestAnswerAdmin(admin.ModelAdmin):
    list_display  = ['session', 'order', 'question_short', 'selected_label',
                     'correct_label', 'is_correct_icon']
    list_filter   = ['is_correct']
    search_fields = ['session__user__email', 'question__text']
    readonly_fields = ['session', 'question', 'selected_option', 'is_correct',
                       'time_spent_seconds', 'answered_at']

    def question_short(self, obj):
        return obj.question.text[:50] + '...'
    question_short.short_description = 'Savol'

    def selected_label(self, obj):
        if obj.selected_option:
            return f"{obj.selected_option.label}: {obj.selected_option.text[:30]}"
        return '— (o\'tkazib yuborilgan)'
    selected_label.short_description = 'Tanlangan javob'

    def correct_label(self, obj):
        correct = obj.question.correct_option
        if correct:
            return f"{correct.label}: {correct.text[:30]}"
        return '-'
    correct_label.short_description = "To'g'ri javob"

    def is_correct_icon(self, obj):
        if obj.selected_option is None:
            return format_html('<span style="color:#6B7280">⏭ O\'tkazildi</span>')
        if obj.is_correct:
            return format_html('<span style="color:#10B981;font-size:1.2em">✓</span>')
        return format_html('<span style="color:#EF4444;font-size:1.2em">✗</span>')
    is_correct_icon.short_description = 'Natija'
