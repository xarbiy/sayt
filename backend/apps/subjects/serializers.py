"""
Subjects - Serializers
"""

from rest_framework import serializers
from .models import Subject, Topic, Question, Option


class OptionSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Option
        fields = ['id', 'label', 'text', 'image']
        # is_correct — test vaqtida YASHIRILADI


class OptionWithAnswerSerializer(serializers.ModelSerializer):
    """Natija ko'rsatishda — to'g'ri javob ham ko'rinadi"""
    class Meta:
        model  = Option
        fields = ['id', 'label', 'text', 'image', 'is_correct']


class TopicSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Topic
        fields = ['id', 'name', 'description', 'order']


class SubjectListSerializer(serializers.ModelSerializer):
    """Fan ro'yxati uchun qisqa"""
    class Meta:
        model  = Subject
        fields = ['id', 'name_uz', 'code', 'subject_type', 'icon',
                  'color', 'total_questions', 'is_active']


class SubjectDetailSerializer(serializers.ModelSerializer):
    """Fan tafsilotlari (mavzular bilan)"""
    topics = TopicSerializer(many=True, read_only=True)

    class Meta:
        model  = Subject
        fields = ['id', 'name_uz', 'name_ru', 'code', 'subject_type',
                  'icon', 'color', 'description', 'total_questions',
                  'is_active', 'topics']


class QuestionSerializer(serializers.ModelSerializer):
    """Test vaqtida — to'g'ri javob ko'rinmaydi"""
    options = OptionSerializer(many=True, read_only=True)
    subject_name = serializers.CharField(source='subject.name_uz', read_only=True)
    topic_name   = serializers.CharField(source='topic.name', read_only=True, default=None)

    class Meta:
        model  = Question
        fields = ['id', 'text', 'image', 'difficulty', 'subject',
                  'subject_name', 'topic', 'topic_name', 'options']


class QuestionWithAnswerSerializer(serializers.ModelSerializer):
    """Natija ko'rsatishda — to'g'ri javob va tushuntirish ko'rinadi"""
    options      = OptionWithAnswerSerializer(many=True, read_only=True)
    subject_name = serializers.CharField(source='subject.name_uz', read_only=True)
    topic_name   = serializers.CharField(source='topic.name', read_only=True, default=None)

    class Meta:
        model  = Question
        fields = ['id', 'text', 'image', 'difficulty', 'subject',
                  'subject_name', 'topic', 'topic_name',
                  'options', 'explanation', 'correct_rate']
