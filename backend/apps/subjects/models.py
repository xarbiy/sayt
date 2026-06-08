"""
Subjects App - Fan va savol modellari
"""

from django.db import models
from django.utils.translation import gettext_lazy as _


class Subject(models.Model):
    """
    Fan modeli.
    Majburiy (ona tili, matematika, tarix) va asosiy fanlar.
    """

    class SubjectType(models.TextChoices):
        MANDATORY = 'mandatory', 'Majburiy fan'
        MAIN      = 'main',      'Asosiy fan'

    class Language(models.TextChoices):
        UZBEK   = 'uz', 'O\'zbekcha'
        RUSSIAN = 'ru', 'Ruscha'

    name        = models.CharField(_('Fan nomi'), max_length=100)
    name_uz     = models.CharField(_('O\'zbekcha nomi'), max_length=100)
    name_ru     = models.CharField(_('Ruscha nomi'), max_length=100, blank=True)
    code        = models.CharField(_('Kod'), max_length=20, unique=True)
    subject_type = models.CharField(_('Fan turi'), max_length=10, choices=SubjectType.choices)
    icon        = models.CharField(_('Emoji icon'), max_length=10, default='📚')
    color       = models.CharField(_('Rang (hex)'), max_length=7, default='#3B82F6')
    description = models.TextField(_('Tavsif'), blank=True)
    is_active   = models.BooleanField(_('Faol'), default=True)
    order       = models.PositiveSmallIntegerField(_('Tartib'), default=0)

    # Statistika (denormalized — tez o'qish uchun)
    total_questions = models.PositiveIntegerField(default=0)

    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Fan'
        verbose_name_plural = 'Fanlar'
        ordering = ['order', 'name']

    def __str__(self):
        return self.name_uz


class Topic(models.Model):
    """
    Fan mavzusi — zaif tomonlarni tahlil qilish uchun
    """
    subject     = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='topics')
    name        = models.CharField(_('Mavzu nomi'), max_length=200)
    description = models.TextField(_('Tavsif'), blank=True)
    order       = models.PositiveSmallIntegerField(default=0)
    is_active   = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'Mavzu'
        verbose_name_plural = 'Mavzular'
        ordering = ['subject', 'order']
        unique_together = ['subject', 'name']

    def __str__(self):
        return f"{self.subject.name_uz} → {self.name}"


class Question(models.Model):
    """
    Savol modeli. DTM formatidagi ko'p tanlovli savollar.
    """

    class Difficulty(models.TextChoices):
        EASY   = 'easy',   'Oson'
        MEDIUM = 'medium', 'O\'rtacha'
        HARD   = 'hard',   'Qiyin'

    subject     = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='questions')
    topic       = models.ForeignKey(Topic, on_delete=models.SET_NULL, null=True, blank=True, related_name='questions')
    text        = models.TextField(_('Savol matni'))
    image       = models.ImageField(_('Rasm'), upload_to='questions/', null=True, blank=True)
    difficulty  = models.CharField(_('Qiyinlik'), max_length=10, choices=Difficulty.choices, default=Difficulty.MEDIUM)
    explanation = models.TextField(_('Tushuntirish'), blank=True, help_text='To\'g\'ri javobning tushuntirilishi')
    year        = models.PositiveSmallIntegerField(_('Yil'), null=True, blank=True, help_text='DTM imtihon yili')
    is_active   = models.BooleanField(default=True)
    times_shown     = models.PositiveIntegerField(default=0)
    times_correct   = models.PositiveIntegerField(default=0)

    created_at  = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Savol'
        verbose_name_plural = 'Savollar'
        indexes = [
            models.Index(fields=['subject', 'difficulty']),
            models.Index(fields=['subject', 'topic']),
            models.Index(fields=['is_active']),
        ]

    def __str__(self):
        return f"[{self.subject.code}] {self.text[:80]}..."

    @property
    def correct_rate(self):
        if self.times_shown == 0:
            return 0
        return round((self.times_correct / self.times_shown) * 100, 1)

    @property
    def correct_option(self):
        return self.options.filter(is_correct=True).first()


class Option(models.Model):
    """
    Javob varianti. Har bir savol uchun 4 ta variant.
    """

    class Label(models.TextChoices):
        A = 'A', 'A'
        B = 'B', 'B'
        C = 'C', 'C'
        D = 'D', 'D'

    question    = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='options')
    label       = models.CharField(_('Variant'), max_length=1, choices=Label.choices)
    text        = models.TextField(_('Variant matni'))
    image       = models.ImageField(_('Rasm'), upload_to='options/', null=True, blank=True)
    is_correct  = models.BooleanField(_('To\'g\'ri javob'), default=False)

    class Meta:
        verbose_name = 'Variant'
        verbose_name_plural = 'Variantlar'
        ordering = ['label']
        unique_together = ['question', 'label']

    def __str__(self):
        mark = '✓' if self.is_correct else ' '
        return f"[{mark}] {self.label}: {self.text[:50]}"
