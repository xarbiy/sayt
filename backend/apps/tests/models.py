"""
Tests App - Test sessiyasi va savol-javob modellari
"""

from django.db import models
from django.conf import settings
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from apps.subjects.models import Subject, Question


class ExamConfig(models.Model):
    """
    Imtihon konfiguratsiyasi — qaysi fanlardan nechta savol.
    """

    class ExamType(models.TextChoices):
        FULL_EXAM   = 'full_exam',   'To\'liq DTM imtihoni'
        PRACTICE    = 'practice',    'Mashq testi'
        SUBJECT     = 'subject',     'Fan bo\'yicha test'
        RETRY       = 'retry',       'Xatolarni qayta ishlash'

    name            = models.CharField(_('Konfiguratsiya nomi'), max_length=100)
    exam_type       = models.CharField(_('Imtihon turi'), max_length=20, choices=ExamType.choices)
    duration_minutes = models.PositiveSmallIntegerField(_('Vaqt (daqiqa)'), default=180)
    is_active       = models.BooleanField(default=True)
    description     = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Imtihon konfiguratsiyasi'
        verbose_name_plural = 'Imtihon konfiguratsiyalari'

    def __str__(self):
        return self.name


class ExamConfigSubject(models.Model):
    """
    Konfiguratsiyaga qaysi fan, nechta savol kiradi
    """
    config          = models.ForeignKey(ExamConfig, on_delete=models.CASCADE, related_name='subject_configs')
    subject         = models.ForeignKey(Subject, on_delete=models.CASCADE)
    question_count  = models.PositiveSmallIntegerField(_('Savollar soni'))
    is_mandatory    = models.BooleanField(_('Majburiy'), default=False)

    class Meta:
        verbose_name = 'Imtihon fani'
        verbose_name_plural = 'Imtihon fanlari'
        unique_together = ['config', 'subject']

    def __str__(self):
        return f"{self.config.name} | {self.subject.name_uz} ({self.question_count} ta)"


class TestSession(models.Model):
    """
    Test sessiyasi — foydalanuvchi boshlagan har bir test.
    """

    class Status(models.TextChoices):
        IN_PROGRESS = 'in_progress', 'Jarayonda'
        COMPLETED   = 'completed',   'Yakunlangan'
        ABANDONED   = 'abandoned',   'Tark etilgan'
        TIMED_OUT   = 'timed_out',   'Vaqt tugagan'

    class Mode(models.TextChoices):
        REAL_EXAM   = 'real_exam',   'Haqiqiy imtihon'
        PRACTICE    = 'practice',    'Mashq'
        RETRY       = 'retry',       'Xatolarni qayta ishlash'
        SUBJECT     = 'subject',     'Fan bo\'yicha'

    user            = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='test_sessions'
    )
    config          = models.ForeignKey(
        ExamConfig,
        on_delete=models.SET_NULL,
        null=True,
        related_name='sessions'
    )
    mode            = models.CharField(_('Rejim'), max_length=20, choices=Mode.choices, default=Mode.PRACTICE)
    status          = models.CharField(_('Holat'), max_length=20, choices=Status.choices, default=Status.IN_PROGRESS)

    # Vaqt boshqaruvi
    started_at      = models.DateTimeField(default=timezone.now)
    finished_at     = models.DateTimeField(null=True, blank=True)
    duration_minutes = models.PositiveSmallIntegerField(_('Berilgan vaqt'), default=180)
    time_spent_seconds = models.PositiveIntegerField(_('Sarflangan vaqt (soniya)'), default=0)

    # Natijalar (denormalized — tez o'qish)
    total_questions     = models.PositiveSmallIntegerField(default=0)
    correct_count       = models.PositiveSmallIntegerField(default=0)
    incorrect_count     = models.PositiveSmallIntegerField(default=0)
    skipped_count       = models.PositiveSmallIntegerField(default=0)
    total_score         = models.FloatField(default=0.0)
    max_possible_score  = models.FloatField(default=189.0)
    percentage          = models.FloatField(default=0.0)

    # Qo'shimcha ma'lumot
    subjects_taken      = models.ManyToManyField(Subject, blank=True)
    is_real_exam_mode   = models.BooleanField(default=False)

    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Test sessiyasi'
        verbose_name_plural = 'Test sessiyalari'
        ordering = ['-started_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['user', '-started_at']),
        ]

    def __str__(self):
        return f"{self.user.get_full_name()} | {self.get_mode_display()} | {self.total_score} ball"

    @property
    def duration_seconds(self):
        return self.duration_minutes * 60

    @property
    def is_timed_out(self):
        if self.status != 'in_progress':
            return False
        elapsed = (timezone.now() - self.started_at).total_seconds()
        return elapsed > self.duration_seconds

    def complete(self):
        """Testni yakunlash"""
        self.status = self.Status.COMPLETED
        self.finished_at = timezone.now()
        self.time_spent_seconds = int((self.finished_at - self.started_at).total_seconds())
        self._calculate_score()
        self.save()

    def _calculate_score(self):
        """Ball hisoblash"""
        answers = self.answers.select_related('question__subject')
        correct = answers.filter(is_correct=True)
        incorrect = answers.filter(is_correct=False, selected_option__isnull=False)
        skipped = answers.filter(selected_option__isnull=True)

        self.correct_count = correct.count()
        self.incorrect_count = incorrect.count()
        self.skipped_count = skipped.count()
        self.total_questions = answers.count()

        score = 0.0
        dtm = settings.DTM_SETTINGS
        for answer in correct:
            subject_type = answer.question.subject.subject_type
            if subject_type == 'mandatory':
                score += dtm['POINTS_PER_CORRECT_MANDATORY']
            else:
                score += dtm['POINTS_PER_CORRECT_MAIN']

        self.total_score = round(score, 1)
        if self.max_possible_score > 0:
            self.percentage = round((self.total_score / self.max_possible_score) * 100, 1)


class TestAnswer(models.Model):
    """
    Har bir savolga berilgan javob
    """
    session         = models.ForeignKey(TestSession, on_delete=models.CASCADE, related_name='answers')
    question        = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='user_answers')
    selected_option = models.ForeignKey(
        'subjects.Option',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='chosen_answers'
    )
    is_correct      = models.BooleanField(default=False)
    time_spent_seconds = models.PositiveSmallIntegerField(default=0, help_text='Bu savolga sarflangan vaqt')
    order           = models.PositiveSmallIntegerField(default=0, help_text='Savol tartib raqami')

    answered_at     = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Test javobi'
        verbose_name_plural = 'Test javoblari'
        ordering = ['order']
        unique_together = ['session', 'question']
        indexes = [
            models.Index(fields=['session', 'is_correct']),
        ]

    def __str__(self):
        status = '✓' if self.is_correct else '✗'
        return f"[{status}] {self.session} | Q{self.order}"

    def save(self, *args, **kwargs):
        # Javob to'g'riligini avtomatik tekshirish
        if self.selected_option:
            self.is_correct = self.selected_option.is_correct
            if not self.answered_at:
                self.answered_at = timezone.now()
        super().save(*args, **kwargs)

        # Savol statistikasini yangilash
        q = self.question
        q.times_shown = q.user_answers.count()
        q.times_correct = q.user_answers.filter(is_correct=True).count()
        q.save(update_fields=['times_shown', 'times_correct'])
