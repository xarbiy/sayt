"""
Tests - Views
"""

from rest_framework import generics, status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema

from .models import TestSession, TestAnswer, ExamConfig
from .serializers import (
    StartTestSerializer,
    TestSessionSerializer,
    TestSessionListSerializer,
    TestSessionResultSerializer,
    TestAnswerSerializer,
    ExamConfigSerializer,
)
from .services import TestGeneratorService


class ExamConfigListView(generics.ListAPIView):
    """Mavjud imtihon konfiguratsiyalari"""
    serializer_class   = ExamConfigSerializer
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(summary="Imtihon konfiguratsiyalari", tags=['Tests'])
    def get_queryset(self):
        return ExamConfig.objects.filter(is_active=True).prefetch_related(
            'subject_configs__subject'
        )


class StartTestView(APIView):
    """Yangi test boshlash"""
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(summary="Test boshlash", tags=['Tests'])
    def post(self, request):
        serializer = StartTestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        mode        = serializer.validated_data['mode']
        subject_ids = serializer.validated_data.get('subject_ids', [])
        user        = request.user

        try:
            if mode == TestSession.Mode.REAL_EXAM:
                session = TestGeneratorService.generate_full_exam(user, subject_ids)
            elif mode == TestSession.Mode.PRACTICE:
                session = TestGeneratorService.generate_practice(user, subject_ids or None)
            elif mode == TestSession.Mode.RETRY:
                session_id = request.data.get('session_id')
                if not session_id:
                    return Response({'error': 'session_id kerak'}, status=400)
                session = TestGeneratorService.generate_retry(user, session_id)
            elif mode == TestSession.Mode.SUBJECT:
                session = TestGeneratorService.generate_subject_test(user, subject_ids)
            else:
                return Response({'error': 'Noto\'g\'ri rejim'}, status=400)

        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            TestSessionSerializer(session).data,
            status=status.HTTP_201_CREATED
        )


class TestSessionDetailView(generics.RetrieveAPIView):
    """Faol test sessiyasini ko'rish"""
    serializer_class   = TestSessionSerializer
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(summary="Test sessiyasini ko'rish", tags=['Tests'])
    def get_object(self):
        session = TestSession.objects.get(
            id=self.kwargs['pk'],
            user=self.request.user
        )
        # Vaqt tugagan bo'lsa — avtomatik yakunlash
        if session.is_timed_out:
            session.status = TestSession.Status.TIMED_OUT
            session.complete()
        return session


class SubmitAnswerView(APIView):
    """Bitta savolga javob berish (real-time)"""
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(summary="Savolga javob berish", tags=['Tests'])
    def post(self, request, session_id):
        try:
            session = TestSession.objects.get(
                id=session_id,
                user=request.user,
                status=TestSession.Status.IN_PROGRESS
            )
        except TestSession.DoesNotExist:
            return Response({'error': 'Sessiya topilmadi yoki tugallangan'}, status=404)

        if session.is_timed_out:
            session.complete()
            return Response({'error': 'Vaqt tugadi', 'session_id': session.id}, status=400)

        serializer = TestAnswerSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        question_id     = serializer.validated_data['question'].id
        selected_option = serializer.validated_data.get('selected_option')

        try:
            answer = TestAnswer.objects.get(session=session, question_id=question_id)
            answer.selected_option = selected_option
            answer.save()
        except TestAnswer.DoesNotExist:
            return Response({'error': 'Savol bu sessiyaga tegishli emas'}, status=400)

        return Response({
            'question_id':  question_id,
            'is_answered':  answer.selected_option is not None,
            'answer_id':    answer.id,
        })


class FinishTestView(APIView):
    """Testni yakunlash"""
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(summary="Testni yakunlash", tags=['Tests'])
    def post(self, request, session_id):
        try:
            session = TestSession.objects.get(
                id=session_id,
                user=request.user,
                status=TestSession.Status.IN_PROGRESS
            )
        except TestSession.DoesNotExist:
            return Response({'error': 'Sessiya topilmadi'}, status=404)

        session.complete()

        # Natija yaratish
        from apps.results.services import ResultService
        result = ResultService.create_result(session)

        return Response({
            'message':  'Test muvaffaqiyatli yakunlandi!',
            'result_id': result.id,
            'session':  TestSessionResultSerializer(session).data,
        })


class TestResultDetailView(generics.RetrieveAPIView):
    """Yakunlangan test natijasi"""
    serializer_class   = TestSessionResultSerializer
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(summary="Test natijasi", tags=['Tests'])
    def get_object(self):
        return TestSession.objects.get(
            id=self.kwargs['pk'],
            user=self.request.user,
            status__in=[
                TestSession.Status.COMPLETED,
                TestSession.Status.TIMED_OUT,
            ]
        )


class MyTestHistoryView(generics.ListAPIView):
    """Foydalanuvchining test tarixi"""
    serializer_class   = TestSessionListSerializer
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(summary="Test tarixi", tags=['Tests'])
    def get_queryset(self):
        return TestSession.objects.filter(
            user=self.request.user,
            status__in=['completed', 'timed_out']
        ).order_by('-started_at')
