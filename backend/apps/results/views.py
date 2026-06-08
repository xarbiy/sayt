"""
Results - Views
"""

from rest_framework import generics, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema
from django.utils import timezone
from datetime import timedelta

from .models import TestResult, WeakTopic, DailyActivity
from .serializers import (
    TestResultSerializer,
    WeakTopicSerializer,
    DailyActivitySerializer,
    ProgressSummarySerializer,
)


class ResultListView(generics.ListAPIView):
    """Foydalanuvchi natijalari tarixi"""
    serializer_class   = TestResultSerializer
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(summary="Natijalar tarixi", tags=['Results'])
    def get_queryset(self):
        return TestResult.objects.filter(
            user=self.request.user
        ).select_related('session').prefetch_related(
            'subject_results__subject'
        ).order_by('-created_at')


class ResultDetailView(generics.RetrieveAPIView):
    """Bitta natija tafsilotlari"""
    serializer_class   = TestResultSerializer
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(summary="Natija tafsilotlari", tags=['Results'])
    def get_object(self):
        return TestResult.objects.get(
            id=self.kwargs['pk'],
            user=self.request.user
        )


class WeakTopicsView(generics.ListAPIView):
    """Foydalanuvchining zaif mavzulari"""
    serializer_class   = WeakTopicSerializer
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(summary="Zaif mavzular", tags=['Results'])
    def get_queryset(self):
        return WeakTopic.objects.filter(
            user=self.request.user
        ).select_related('topic', 'subject').order_by('accuracy')[:20]


class ProgressView(APIView):
    """To'liq progress va statistika"""
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(summary="Progress statistikasi", tags=['Results'])
    def get(self, request):
        user = request.user
        last_7_days = timezone.now().date() - timedelta(days=7)

        try:
            stats = user.stats
        except Exception:
            from apps.accounts.models import UserStats
            stats, _ = UserStats.objects.get_or_create(user=user)

        daily = DailyActivity.objects.filter(
            user=user, date__gte=last_7_days
        ).order_by('date')

        weak_topics = WeakTopic.objects.filter(
            user=user, accuracy__lt=60
        ).select_related('topic', 'subject').order_by('accuracy')[:10]

        return Response({
            'total_tests':      user.total_tests_taken,
            'total_questions':  stats.total_questions,
            'correct_answers':  stats.correct_answers,
            'accuracy':         stats.accuracy_percent,
            'average_score':    user.average_score,
            'best_score':       user.best_score,
            'current_streak':   stats.current_streak,
            'longest_streak':   stats.longest_streak,
            'rank':             stats.rank,
            'last_7_days':      DailyActivitySerializer(daily, many=True).data,
            'weak_topics':      WeakTopicSerializer(weak_topics, many=True).data,
        })


class DailyActivityView(generics.ListAPIView):
    """Kunlik faollik (grafik uchun)"""
    serializer_class   = DailyActivitySerializer
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(summary="Kunlik faollik", tags=['Results'])
    def get_queryset(self):
        days = int(self.request.query_params.get('days', 30))
        since = timezone.now().date() - timedelta(days=days)
        return DailyActivity.objects.filter(
            user=self.request.user, date__gte=since
        ).order_by('date')
