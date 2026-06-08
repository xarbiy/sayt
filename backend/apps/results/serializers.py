"""
Results - Serializers
"""

from rest_framework import serializers
from .models import TestResult, SubjectResult, WeakTopic, DailyActivity
from apps.subjects.serializers import SubjectListSerializer, TopicSerializer


class SubjectResultSerializer(serializers.ModelSerializer):
    subject = SubjectListSerializer(read_only=True)

    class Meta:
        model  = SubjectResult
        fields = ['subject', 'total_questions', 'correct_count',
                  'incorrect_count', 'skipped_count', 'score', 'percentage']


class TestResultSerializer(serializers.ModelSerializer):
    subject_results = SubjectResultSerializer(many=True, read_only=True)
    grade           = serializers.CharField(read_only=True)
    time_formatted  = serializers.CharField(read_only=True)

    class Meta:
        model  = TestResult
        fields = [
            'id', 'total_score', 'max_possible_score', 'percentage',
            'passed', 'grade', 'time_spent_seconds', 'time_formatted',
            'created_at', 'subject_results',
        ]


class WeakTopicSerializer(serializers.ModelSerializer):
    topic   = TopicSerializer(read_only=True)
    subject = SubjectListSerializer(read_only=True)

    class Meta:
        model  = WeakTopic
        fields = ['id', 'topic', 'subject', 'total_attempts',
                  'correct_count', 'accuracy', 'last_attempted']


class DailyActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model  = DailyActivity
        fields = ['date', 'tests_count', 'questions_count',
                  'correct_count', 'study_minutes', 'best_score']


class ProgressSummarySerializer(serializers.Serializer):
    """Progress overview uchun"""
    total_tests     = serializers.IntegerField()
    total_questions = serializers.IntegerField()
    correct_answers = serializers.IntegerField()
    accuracy        = serializers.FloatField()
    average_score   = serializers.FloatField()
    best_score      = serializers.FloatField()
    current_streak  = serializers.IntegerField()
    longest_streak  = serializers.IntegerField()
    rank            = serializers.IntegerField(allow_null=True)
    last_7_days     = DailyActivitySerializer(many=True)
    weak_topics     = WeakTopicSerializer(many=True)
    subject_stats   = SubjectResultSerializer(many=True)
