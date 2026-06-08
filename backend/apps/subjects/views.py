"""
Subjects - Views
"""

from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter
from drf_spectacular.utils import extend_schema

from .models import Subject, Topic, Question
from .serializers import (
    SubjectListSerializer,
    SubjectDetailSerializer,
    TopicSerializer,
    QuestionSerializer,
)


class SubjectListView(generics.ListAPIView):
    """Barcha fanlar ro'yxati"""
    serializer_class   = SubjectListSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends    = [DjangoFilterBackend]
    filterset_fields   = ['subject_type', 'is_active']

    @extend_schema(summary="Fanlar ro'yxati", tags=['Subjects'])
    def get_queryset(self):
        return Subject.objects.filter(is_active=True).order_by('order')


class SubjectDetailView(generics.RetrieveAPIView):
    """Fan tafsilotlari"""
    serializer_class   = SubjectDetailSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    queryset           = Subject.objects.filter(is_active=True)

    @extend_schema(summary="Fan tafsilotlari", tags=['Subjects'])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


class TopicListView(generics.ListAPIView):
    """Fan mavzulari"""
    serializer_class   = TopicSerializer
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(summary="Fan mavzulari", tags=['Subjects'])
    def get_queryset(self):
        subject_id = self.kwargs.get('subject_id')
        return Topic.objects.filter(subject_id=subject_id, is_active=True).order_by('order')


class QuestionListView(generics.ListAPIView):
    """Savollar ro'yxati (admin uchun)"""
    serializer_class   = QuestionSerializer
    permission_classes = [permissions.IsAdminUser]
    filter_backends    = [DjangoFilterBackend, SearchFilter]
    filterset_fields   = ['subject', 'topic', 'difficulty']
    search_fields      = ['text']

    @extend_schema(summary="Savollar ro'yxati (admin)", tags=['Questions'])
    def get_queryset(self):
        return Question.objects.filter(is_active=True).select_related('subject', 'topic').prefetch_related('options')


class MandatorySubjectsView(APIView):
    """Majburiy fanlar (ona tili, matematika, tarix)"""
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    @extend_schema(summary="Majburiy fanlar", tags=['Subjects'])
    def get(self, request):
        subjects = Subject.objects.filter(
            subject_type='mandatory', is_active=True
        ).order_by('order')
        return Response(SubjectListSerializer(subjects, many=True).data)


class MainSubjectsView(APIView):
    """Asosiy fanlar"""
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    @extend_schema(summary="Asosiy fanlar", tags=['Subjects'])
    def get(self, request):
        subjects = Subject.objects.filter(
            subject_type='main', is_active=True
        ).order_by('order')
        return Response(SubjectListSerializer(subjects, many=True).data)
