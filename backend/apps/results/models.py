"""
Results App - Natija va tahlil modellari
"""

from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from apps.subjects.models import Subject, Topic
from apps.tests.models import TestSession


class TestResult(models.Model):
    """
    Test natijasi — TestSession tugagach yaratiladi.
    Tafsilotli tahlil saqlaydi.
    """
    session     = models.OneToOneField(TestSession, on_delete=models.CASCADE, related_name='result')
    user        = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='results'
    )

    # Umumiy natija
    total_score         = models.FloatField()
    max_possible_score  = models.FloatField()
    percentage          = models.FloatField()
    passed              = models.BooleanField(default=False)  # >126 ball — o'tgan

    # Vaqt
    time_spent_seconds  = models.PositiveIntegerField()
    created_at          = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Test natijasi'
        verbose_name_plural = 'Test natijalari'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['user', 'total_score']),
        ]

    def __str__(self):
        return f"{self.user.get_full_name()} | {self.total_score}/{self.max_possible_score}"

    @property
    def grade(self):
        """Ball asosida baho"""
        p = self.percentage
        if p >= 85:   return 'A'
        elif p >= 70: return 'B'
        elif p >= 55: return 'C'
        elif p >= 40: return 'D'
        else:         return 'F'

    @property
    def time_formatted(self):
        m, s = divmod(self.time_spent_seconds, 60)
        h, m = divmod(m, 60)
        if h:
            return f"{h}:{m:02d}:{s:02d}"
        return f"{m}:{s:02d}"


class SubjectResult(models.Model):
    """
    Har bir fan bo'yicha alohida natija
    """
    result          = models.ForeignKey(TestResult, on_delete=models.CASCADE, related_name='subject_results')
    subject         = models.ForeignKey(Subject, on_delete=models.CASCADE)
    total_questions = models.PositiveSmallIntegerField()
    correct_count   = models.PositiveSmallIntegerField(default=0)
    incorrect_count = models.PositiveSmallIntegerField(default=0)
    skipped_count   = models.PositiveSmallIntegerField(default=0)
    score           = models.FloatField(default=0.0)
    percentage      = models.FloatField(default=0.0)

    class Meta:
        verbose_name = 'Fan natijasi'
        verbose_name_plural = 'Fan natijalari'
        unique_together = ['result', 'subject']

    def __str__(self):
        return f"{self.subject.name_uz}: {self.correct_count}/{self.total_questions}"


class WeakTopic(models.Model):
    """
    Foydalanuvchining zaif mavzulari — analitika uchun.
    Har bir test yakunlanganda avtomatik yangilanadi.
    """
    user            = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='weak_topics'
    )
    topic           = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name='weak_for_users')
    subject         = models.ForeignKey(Subject, on_delete=models.CASCADE)
    total_attempts  = models.PositiveIntegerField(default=0)
    correct_count   = models.PositiveIntegerField(default=0)
    accuracy        = models.FloatField(default=0.0)  # 0-100%
    last_attempted  = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Zaif mavzu'
        verbose_name_plural = 'Zaif mavzular'
        unique_together = ['user', 'topic']
        ordering = ['accuracy']

    def __str__(self):
        return f"{self.user.username} | {self.topic.name} ({self.accuracy}%)"

    def update_accuracy(self):
        if self.total_attempts > 0:
            self.accuracy = round((self.correct_count / self.total_attempts) * 100, 1)


class DailyActivity(models.Model):
    """
    Kunlik faollik — streak va progress tracking uchun
    """
    user            = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='daily_activities'
    )
    date            = models.DateField()
    tests_count     = models.PositiveSmallIntegerField(default=0)
    questions_count = models.PositiveSmallIntegerField(default=0)
    correct_count   = models.PositiveSmallIntegerField(default=0)
    study_minutes   = models.PositiveSmallIntegerField(default=0)
    best_score      = models.FloatField(default=0.0)

    class Meta:
        verbose_name = 'Kunlik faollik'
        verbose_name_plural = 'Kunlik faolliklar'
        unique_together = ['user', 'date']
        ordering = ['-date']

    def __str__(self):
        return f"{self.user.username} | {self.date}"
