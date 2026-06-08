"""
Tests - Business Logic (Service Layer)
Clean code: view'dan logikani ajratish
"""

import random
from django.conf import settings
from apps.subjects.models import Subject, Question
from .models import TestSession, TestAnswer, ExamConfig


class TestGeneratorService:
    """
    Test generatsiyasi — tasodifiy savollar tanlash.
    Strategy pattern: turli rejimlar uchun turli strategiyalar.
    """

    DTM = settings.DTM_SETTINGS

    @classmethod
    def generate_full_exam(cls, user, main_subject_ids: list) -> TestSession:
        """
        To'liq DTM imtihoni:
        3 majburiy fan × 10 savol + 2 asosiy fan × 30 savol = 90 savol
        """
        mandatory_subjects = Subject.objects.filter(
            subject_type='mandatory', is_active=True
        )
        main_subjects = Subject.objects.filter(
            id__in=main_subject_ids, subject_type='main', is_active=True
        )

        if main_subjects.count() != 2:
            raise ValueError('Aynan 2 ta asosiy fan tanlanishi kerak')

        session = TestSession.objects.create(
            user=user,
            mode=TestSession.Mode.REAL_EXAM,
            duration_minutes=cls.DTM['EXAM_DURATION_MINUTES'],
            max_possible_score=cls.DTM['MAX_SCORE'],
            is_real_exam_mode=True,
        )
        session.subjects_taken.set(list(mandatory_subjects) + list(main_subjects))

        questions = []
        for subject in mandatory_subjects:
            qs = cls._get_random_questions(
                subject, cls.DTM['QUESTIONS_PER_MANDATORY_SUBJECT']
            )
            questions.extend(qs)

        for subject in main_subjects:
            qs = cls._get_random_questions(
                subject, cls.DTM['QUESTIONS_PER_MAIN_SUBJECT']
            )
            questions.extend(qs)

        random.shuffle(questions)
        cls._create_answers(session, questions)
        session.total_questions = len(questions)
        session.save(update_fields=['total_questions'])
        return session

    @classmethod
    def generate_practice(cls, user, subject_ids: list = None, count: int = 20) -> TestSession:
        """Mashq testi — ixtiyoriy fanlardan"""
        if subject_ids:
            subjects = Subject.objects.filter(id__in=subject_ids, is_active=True)
        else:
            subjects = Subject.objects.filter(is_active=True)

        session = TestSession.objects.create(
            user=user,
            mode=TestSession.Mode.PRACTICE,
            duration_minutes=60,
            max_possible_score=count * 3.1,
        )
        session.subjects_taken.set(subjects)

        questions = []
        count_per_subject = max(1, count // subjects.count())
        for subject in subjects:
            qs = cls._get_random_questions(subject, count_per_subject)
            questions.extend(qs)

        questions = questions[:count]
        random.shuffle(questions)
        cls._create_answers(session, questions)
        session.total_questions = len(questions)
        session.save(update_fields=['total_questions'])
        return session

    @classmethod
    def generate_retry(cls, user, original_session_id: int) -> TestSession:
        """Xatolarni qayta ishlash testi"""
        try:
            original = TestSession.objects.get(id=original_session_id, user=user)
        except TestSession.DoesNotExist:
            raise ValueError('Test sessiyasi topilmadi')

        wrong_answers = original.answers.filter(
            is_correct=False
        ).select_related('question__subject')
        wrong_questions = [a.question for a in wrong_answers]

        if not wrong_questions:
            raise ValueError('Xato javoblar topilmadi')

        session = TestSession.objects.create(
            user=user,
            mode=TestSession.Mode.RETRY,
            duration_minutes=len(wrong_questions) * 2,
            max_possible_score=len(wrong_questions) * 3.1,
        )
        subjects = set(q.subject for q in wrong_questions)
        session.subjects_taken.set(subjects)

        random.shuffle(wrong_questions)
        cls._create_answers(session, wrong_questions)
        session.total_questions = len(wrong_questions)
        session.save(update_fields=['total_questions'])
        return session

    @classmethod
    def generate_subject_test(cls, user, subject_ids: list, count: int = 30) -> TestSession:
        """Fan bo'yicha test"""
        subjects = Subject.objects.filter(id__in=subject_ids, is_active=True)
        session = TestSession.objects.create(
            user=user,
            mode=TestSession.Mode.SUBJECT,
            duration_minutes=count * 2,
            max_possible_score=count * 3.1,
        )
        session.subjects_taken.set(subjects)

        questions = []
        count_per = max(1, count // len(subject_ids))
        for subject in subjects:
            qs = cls._get_random_questions(subject, count_per)
            questions.extend(qs)

        random.shuffle(questions)
        cls._create_answers(session, questions)
        session.total_questions = len(questions)
        session.save(update_fields=['total_questions'])
        return session

    @staticmethod
    def _get_random_questions(subject: Subject, count: int) -> list:
        """Fandan tasodifiy savollar olish"""
        ids = list(
            Question.objects.filter(
                subject=subject, is_active=True
            ).values_list('id', flat=True)
        )
        selected_ids = random.sample(ids, min(count, len(ids)))
        questions = list(
            Question.objects.filter(id__in=selected_ids).prefetch_related('options')
        )
        return questions

    @staticmethod
    def _create_answers(session: TestSession, questions: list):
        """Har bir savol uchun bo'sh javob yaratish"""
        answers = [
            TestAnswer(session=session, question=q, order=i)
            for i, q in enumerate(questions, 1)
        ]
        TestAnswer.objects.bulk_create(answers)
