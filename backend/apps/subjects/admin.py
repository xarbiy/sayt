"""
Subjects - Admin panel
"""

from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Count
from .models import Subject, Topic, Question, Option


class OptionInline(admin.TabularInline):
    model   = Option
    extra   = 4
    max_num = 4
    fields  = ['label', 'text', 'image', 'is_correct']

    def get_queryset(self, request):
        return super().get_queryset(request).order_by('label')


class TopicInline(admin.TabularInline):
    model   = Topic
    extra   = 1
    fields  = ['name', 'description', 'order', 'is_active']


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display    = ['icon_name', 'code', 'subject_type_badge', 'total_questions_count', 'is_active', 'order']
    list_filter     = ['subject_type', 'is_active']
    search_fields   = ['name_uz', 'code']
    ordering        = ['order']
    list_editable   = ['order', 'is_active']
    inlines         = [TopicInline]
    prepopulated_fields = {}

    fieldsets = (
        ('Asosiy', {
            'fields': ('name_uz', 'name_ru', 'code', 'subject_type', 'description')
        }),
        ('Ko\'rinish', {
            'fields': ('icon', 'color', 'order', 'is_active')
        }),
    )

    def icon_name(self, obj):
        return format_html('<span style="font-size:1.2em">{}</span> <b>{}</b>', obj.icon, obj.name_uz)
    icon_name.short_description = 'Fan'

    def subject_type_badge(self, obj):
        if obj.subject_type == 'mandatory':
            color, label = '#EF4444', 'Majburiy'
        else:
            color, label = '#3B82F6', 'Asosiy'
        return format_html(
            '<span style="background:{};color:white;padding:2px 8px;border-radius:12px;font-size:11px">{}</span>',
            color, label
        )
    subject_type_badge.short_description = 'Turi'

    def total_questions_count(self, obj):
        count = obj.questions.filter(is_active=True).count()
        return format_html('<b>{}</b> ta savol', count)
    total_questions_count.short_description = 'Savollar'

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        # Savollar sonini yangilash
        obj.total_questions = obj.questions.filter(is_active=True).count()
        obj.save(update_fields=['total_questions'])


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display  = ['name', 'subject', 'question_count', 'order', 'is_active']
    list_filter   = ['subject', 'is_active']
    search_fields = ['name', 'subject__name_uz']
    ordering      = ['subject', 'order']
    list_editable = ['order', 'is_active']

    def question_count(self, obj):
        return obj.questions.filter(is_active=True).count()
    question_count.short_description = 'Savollar'


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display    = ['short_text', 'subject', 'topic', 'difficulty_badge',
                       'correct_rate_display', 'year', 'is_active']
    list_filter     = ['subject', 'difficulty', 'is_active', 'year']
    search_fields   = ['text']
    ordering        = ['-created_at']
    list_editable   = ['is_active']
    inlines         = [OptionInline]
    readonly_fields = ['times_shown', 'times_correct', 'correct_rate', 'created_at', 'updated_at']
    list_per_page   = 25

    fieldsets = (
        ('Savol', {
            'fields': ('subject', 'topic', 'text', 'image', 'difficulty', 'year')
        }),
        ('Tushuntirish', {
            'fields': ('explanation',),
            'classes': ('collapse',)
        }),
        ('Statistika', {
            'fields': ('times_shown', 'times_correct', 'correct_rate', 'is_active'),
            'classes': ('collapse',)
        }),
        ('Vaqt', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def short_text(self, obj):
        text = obj.text[:70] + '...' if len(obj.text) > 70 else obj.text
        return format_html('<span title="{}">{}</span>', obj.text, text)
    short_text.short_description = 'Savol matni'

    def difficulty_badge(self, obj):
        colors = {'easy': '#10B981', 'medium': '#F59E0B', 'hard': '#EF4444'}
        labels = {'easy': 'Oson', 'medium': "O'rtacha", 'hard': 'Qiyin'}
        color = colors.get(obj.difficulty, '#6B7280')
        label = labels.get(obj.difficulty, obj.difficulty)
        return format_html(
            '<span style="background:{};color:white;padding:2px 8px;border-radius:12px;font-size:11px">{}</span>',
            color, label
        )
    difficulty_badge.short_description = 'Qiyinlik'

    def correct_rate_display(self, obj):
        rate = obj.correct_rate
        color = '#10B981' if rate >= 60 else '#F59E0B' if rate >= 30 else '#EF4444'
        return format_html('<span style="color:{};font-weight:bold">{}%</span>', color, rate)
    correct_rate_display.short_description = "To'g'ri javob %"

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        # Fan savollar sonini yangilash
        obj.subject.total_questions = obj.subject.questions.filter(is_active=True).count()
        obj.subject.save(update_fields=['total_questions'])

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('subject', 'topic')


@admin.register(Option)
class OptionAdmin(admin.ModelAdmin):
    list_display  = ['question_short', 'label', 'text_short', 'is_correct']
    list_filter   = ['is_correct', 'label']
    search_fields = ['text', 'question__text']

    def question_short(self, obj):
        return obj.question.text[:50] + '...'
    question_short.short_description = 'Savol'

    def text_short(self, obj):
        return obj.text[:60] + '...' if len(obj.text) > 60 else obj.text
    text_short.short_description = 'Variant matni'
