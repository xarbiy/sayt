"""
Tests - Serializers
"""

from rest_framework import serializers
from .models import TestSession, TestAnswer, ExamConfig, ExamConfigSubject
from apps.subjects.serializers import QuestionSerializer, QuestionWithAnswerSerializer, SubjectListSerializer


class ExamConfigSubjectSerializer(serializers.ModelSerializer):
    subject = SubjectListSerializer(read_only=True)

    class Meta:
        model  = ExamConfigSubject
        fields = ['subject', 'question_count', 'is_mandatory']


class ExamConfigSerializer(serializers.ModelSerializer):
    subject_configs = ExamConfigSubjectSerializer(many=True, read_only=True)

    class Meta:
        model  = ExamConfig
        fields = ['id', 'name', 'exam_type', 'duration_minutes',
                  'description', 'subject_configs']


class StartTestSerializer(serializers.Serializer):
    """Test boshlash uchun kirish ma'lumotlari"""
    mode         = serializers.ChoiceField(choices=TestSession.Mode.choices)
    subject_ids  = serializers.ListField(
        child=serializers.IntegerField(),
        required=False,
        help_text='Fan bo\'yicha testda kerak (mode=subject)'
    )
    config_id    = serializers.IntegerField(
        required=False,
        help_text='Tayyor konfiguratsiya ID si (ixtiyoriy)'
    )

    def validate(self, attrs):
        mode = attrs.get('mode')
        if mode == 'subject' and not attrs.get('subject_ids'):
            raise serializers.ValidationError({'subject_ids': 'Fan bo\'yicha testda fanlar tanlanishi kerak'})
        return attrs


class TestAnswerSerializer(serializers.ModelSerializer):
    """Savol uchun javob berish"""
    class Meta:
        model  = TestAnswer
        fields = ['question', 'selected_option']

    def validate(self, attrs):
        question = attrs['question']
        selected = attrs.get('selected_option')
        if selected and selected.question != question:
            raise serializers.ValidationError('Bu variant bu savolga tegishli emas')
        return attrs


class TestAnswerResultSerializer(serializers.ModelSerializer):
    """Natijada — to'liq ma'lumot"""
    question        = QuestionWithAnswerSerializer(read_only=True)
    selected_option = serializers.SerializerMethodField()
    correct_option  = serializers.SerializerMethodField()

    class Meta:
        model  = TestAnswer
        fields = ['id', 'question', 'selected_option', 'correct_option',
                  'is_correct', 'time_spent_seconds', 'order']

    def get_selected_option(self, obj):
        if not obj.selected_option:
            return None
        return {
            'id':    obj.selected_option.id,
            'label': obj.selected_option.label,
            'text':  obj.selected_option.text,
        }

    def get_correct_option(self, obj):
        correct = obj.question.correct_option
        if not correct:
            return None
        return {
            'id':    correct.id,
            'label': correct.label,
            'text':  correct.text,
        }


class TestSessionSerializer(serializers.ModelSerializer):
    """Faol test sessiyasi (savollar bilan)"""
    questions       = serializers.SerializerMethodField()
    time_remaining  = serializers.SerializerMethodField()
    subjects        = SubjectListSerializer(source='subjects_taken', many=True, read_only=True)

    class Meta:
        model  = TestSession
        fields = [
            'id', 'mode', 'status', 'started_at',
            'duration_minutes', 'time_remaining',
            'total_questions', 'subjects', 'questions',
            'is_real_exam_mode',
        ]

    def get_questions(self, obj):
        answers = obj.answers.select_related(
            'question__subject', 'question__topic'
        ).prefetch_related('question__options').order_by('order')
        questions = [a.question for a in answers]
        return QuestionSerializer(questions, many=True).data

    def get_time_remaining(self, obj):
        from django.utils import timezone
        elapsed = (timezone.now() - obj.started_at).total_seconds()
        remaining = max(0, obj.duration_seconds - elapsed)
        return int(remaining)


class TestSessionListSerializer(serializers.ModelSerializer):
    """Test ro'yxati uchun qisqa"""
    mode_display   = serializers.CharField(source='get_mode_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model  = TestSession
        fields = [
            'id', 'mode', 'mode_display', 'status', 'status_display',
            'started_at', 'finished_at', 'total_questions',
            'correct_count', 'total_score', 'percentage',
            'time_spent_seconds',
        ]


class TestSessionResultSerializer(serializers.ModelSerializer):
    """Test yakunlangach natija"""
    answers     = TestAnswerResultSerializer(many=True, read_only=True)
    mode_display = serializers.CharField(source='get_mode_display', read_only=True)

    class Meta:
        model  = TestSession
        fields = [
            'id', 'mode', 'mode_display', 'status',
            'started_at', 'finished_at', 'duration_minutes', 'time_spent_seconds',
            'total_questions', 'correct_count', 'incorrect_count', 'skipped_count',
            'total_score', 'max_possible_score', 'percentage',
            'answers',
        ]
