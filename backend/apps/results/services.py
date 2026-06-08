"""
Results - Service Layer
Test yakunlangach natija va statistikani hisoblash
"""

from django.db import transaction
from django.utils import timezone
from django.conf import settings
from apps.tests.models import TestSession, TestAnswer
from apps.subjects.models import Subject
from .models import TestResult, SubjectResult, WeakTopic, DailyActivity


class ResultService:
    """Test natijalarini yaratish va statistikani yangilash"""

    @classmethod
    @transaction.atomic
    def create_result(cls, session: TestSession) -> TestResult:
        """
        TestSession yakunlangach:
        1. TestResult yaratish
        2. SubjectResult (fan bo'yicha) yaratish
        3. WeakTopic yangilash
        4. DailyActivity yangilash
        5. UserStats yangilash
        """
        dtm = settings.DTM_SETTINGS

        # 1. Asosiy natija
        result, _ = TestResult.objects.get_or_create(
            session=session,
            defaults={
                'user':                 session.user,
                'total_score':          session.total_score,
                'max_possible_score':   session.max_possible_score,
                'percentage':           session.percentage,
                'passed':               session.total_score >= 126.0,
                'time_spent_seconds':   session.time_spent_seconds,
            }
        )

        # 2. Har bir fan natijasi
        cls._create_subject_results(session, result)

        # 3. Zaif mavzular yangilash
        cls._update_weak_topics(session)

        # 4. Kunlik faollik
        cls._update_daily_activity(session)

        # 5. UserStats yangilash
        cls._update_user_stats(session.user)

        return result

    @classmethod
    def _create_subject_results(cls, session: TestSession, result: TestResult):
        dtm = settings.DTM_SETTINGS
        answers = session.answers.select_related('question__subject')
        subject_data = {}

        for answer in answers:
            sub_id = answer.question.subject_id
            sub_type = answer.question.subject.subject_type
            if sub_id not in subject_data:
                subject_data[sub_id] = {
                    'subject':      answer.question.subject,
                    'total':        0,
                    'correct':      0,
                    'incorrect':    0,
                    'skipped':      0,
                    'score':        0.0,
                    'type':         sub_type,
                }
            d = subject_data[sub_id]
            d['total'] += 1
            if answer.selected_option is None:
                d['skipped'] += 1
            elif answer.is_correct:
                d['correct'] += 1
                pts = dtm['POINTS_PER_CORRECT_MANDATORY'] if sub_type == 'mandatory' \
                    else dtm['POINTS_PER_CORRECT_MAIN']
                d['score'] += pts
            else:
                d['incorrect'] += 1

        for sub_id, d in subject_data.items():
            pct = round((d['correct'] / d['total']) * 100, 1) if d['total'] > 0 else 0
            SubjectResult.objects.update_or_create(
                result=result, subject=d['subject'],
                defaults={
                    'total_questions': d['total'],
                    'correct_count':   d['correct'],
                    'incorrect_count': d['incorrect'],
                    'skipped_count':   d['skipped'],
                    'score':           round(d['score'], 1),
                    'percentage':      pct,
                }
            )

    @classmethod
    def _update_weak_topics(cls, session: TestSession):
        answers = session.answers.select_related(
            'question__topic', 'question__subject'
        ).exclude(question__topic=None)

        topic_data = {}
        for answer in answers:
            topic = answer.question.topic
            if topic.id not in topic_data:
                topic_data[topic.id] = {
                    'topic':    topic,
                    'subject':  answer.question.subject,
                    'attempts': 0,
                    'correct':  0,
                }
            topic_data[topic.id]['attempts'] += 1
            if answer.is_correct:
                topic_data[topic.id]['correct'] += 1

        for topic_id, d in topic_data.items():
            wt, _ = WeakTopic.objects.get_or_create(
                user=session.user,
                topic=d['topic'],
                defaults={'subject': d['subject']}
            )
            wt.total_attempts += d['attempts']
            wt.correct_count  += d['correct']
            wt.update_accuracy()
            wt.save()

    @classmethod
    def _update_daily_activity(cls, session: TestSession):
        today = timezone.now().date()
        activity, _ = DailyActivity.objects.get_or_create(
            user=session.user, date=today
        )
        activity.tests_count     += 1
        activity.questions_count += session.total_questions
        activity.correct_count   += session.correct_count
        activity.study_minutes   += session.time_spent_seconds // 60
        if session.total_score > activity.best_score:
            activity.best_score = session.total_score
        activity.save()

    @classmethod
    def _update_user_stats(cls, user):
        from apps.accounts.models import UserStats
        stats, _ = UserStats.objects.get_or_create(user=user)

        stats.total_questions += user.test_sessions.filter(
            status='completed'
        ).last().total_questions or 0
        stats.correct_answers = sum(
            s.correct_count for s in user.test_sessions.filter(status='completed')
        )
        stats.total_time_spent = sum(
            s.time_spent_seconds // 60 for s in user.test_sessions.filter(status='completed')
        )

        # Streak hisoblash
        from datetime import timedelta, date
        today = date.today()
        streak = 0
        current_date = today
        while DailyActivity.objects.filter(user=user, date=current_date, tests_count__gt=0).exists():
            streak += 1
            current_date -= timedelta(days=1)

        stats.current_streak = streak
        if streak > stats.longest_streak:
            stats.longest_streak = streak
        stats.last_study_date = today
        stats.save()

        # Reyting yangilash (sodda usul — production'da Celery task qilish kerak)
        cls._update_rankings()

    @staticmethod
    def _update_rankings():
        """Barcha foydalanuvchilar reytingini qayta hisoblash"""
        from apps.accounts.models import User, UserStats
        users_with_scores = (
            User.objects
            .filter(test_sessions__status='completed')
            .distinct()
            .annotate_best_score()  # Custom manager kerak — quyida
        )
        # Oddiy versiya: best_score bo'yicha saralash
        from django.db.models import Max
        from apps.tests.models import TestSession
        user_scores = (
            TestSession.objects
            .filter(status='completed')
            .values('user')
            .annotate(best=Max('total_score'))
            .order_by('-best')
        )
        for rank, item in enumerate(user_scores, 1):
            UserStats.objects.filter(user_id=item['user']).update(rank=rank)
