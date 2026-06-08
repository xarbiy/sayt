"""
Management command: namuna ma'lumotlar yuklash
python manage.py seed_data

Bu buyruq:
1. Fanlarni yaratadi
2. Mavzularni yaratadi
3. Har bir fandan namuna savollar yaratadi
4. Admin foydalanuvchi yaratadi
"""

import random
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from apps.subjects.models import Subject, Topic, Question, Option
from apps.accounts.models import UserStats
from apps.tests.models import ExamConfig, ExamConfigSubject

User = get_user_model()

# ── Namuna savollar bazasi ──────────────────────────────────────────────────

MATEMATIKA_QUESTIONS = [
    {
        "text": "2x² - 5x + 3 = 0 tenglamaning ildizlari yig'indisi nimaga teng?",
        "options": [("A", "5/2", True), ("B", "3/2", False), ("C", "-5/2", False), ("D", "2/3", False)],
        "explanation": "Viet teoremasi: x₁+x₂ = -b/a = 5/2",
        "difficulty": "medium"
    },
    {
        "text": "log₂(8) + log₂(4) ning qiymati qancha?",
        "options": [("A", "5", True), ("B", "6", False), ("C", "7", False), ("D", "4", False)],
        "explanation": "log₂(8)=3, log₂(4)=2, jami=5",
        "difficulty": "easy"
    },
    {
        "text": "sin²α + cos²α = ?",
        "options": [("A", "1", True), ("B", "0", False), ("C", "2", False), ("D", "-1", False)],
        "explanation": "Bu asosiy trigonometrik identlik",
        "difficulty": "easy"
    },
    {
        "text": "Arifmetik progressiya: 2, 5, 8, 11, ... — 10-had nechaga teng?",
        "options": [("A", "29", True), ("B", "28", False), ("C", "30", False), ("D", "27", False)],
        "explanation": "aₙ = a₁ + (n-1)d = 2 + 9×3 = 29",
        "difficulty": "medium"
    },
    {
        "text": "∫2x dx integrali nechaga teng?",
        "options": [("A", "x² + C", True), ("B", "2x² + C", False), ("C", "x + C", False), ("D", "2 + C", False)],
        "explanation": "∫2x dx = 2 × x²/2 + C = x² + C",
        "difficulty": "hard"
    },
]

ONA_TILI_QUESTIONS = [
    {
        "text": "Qaysi so'z ot turkumiga kiradi?",
        "options": [("A", "kitob", True), ("B", "yashil", False), ("C", "yugurmoq", False), ("D", "tez", False)],
        "explanation": "Kitob — predmet nomini bildiradi, demak ot turkumiga kiradi",
        "difficulty": "easy"
    },
    {
        "text": "'Mehribon ona' birikmada 'mehribon' so'zi qaysi turkumga kiradi?",
        "options": [("A", "Sifat", True), ("B", "Ot", False), ("C", "Fe'l", False), ("D", "Ravish", False)],
        "explanation": "Mehribon — predmet belgisini bildiradi, sifat turkumi",
        "difficulty": "easy"
    },
    {
        "text": "Qaysi gapda ega mavjud emas (egasiz gap)?",
        "options": [
            ("A", "Tashqarida yomg'ir yog'yapti.", True),
            ("B", "Bola o'ynaydi.", False),
            ("C", "Ular ketishdi.", False),
            ("D", "Men o'qiyman.", False)
        ],
        "explanation": "Egasiz gaplarda harakat shaxssiz ifodalanadi",
        "difficulty": "medium"
    },
    {
        "text": "'Bog'da gul ochildi' — bu gap qaysi tur?",
        "options": [
            ("A", "Darak gap", True),
            ("B", "So'roq gap", False),
            ("C", "Buyruq gap", False),
            ("D", "His-hayajon gap", False)
        ],
        "explanation": "Darak gap — xabar berish maqsadida aytiladi",
        "difficulty": "easy"
    },
    {
        "text": "Qaysi so'zda imlo xatosi bor?",
        "options": [("A", "adashoq", True), ("B", "adashmoq", False), ("C", "kitob", False), ("D", "maktab", False)],
        "explanation": "'Adashmoq' to'g'ri yozilishi kerak",
        "difficulty": "medium"
    },
]

TARIX_QUESTIONS = [
    {
        "text": "O'zbekiston mustaqilligini qaysi yilda qo'lga kiritdi?",
        "options": [("A", "1991", True), ("B", "1990", False), ("C", "1992", False), ("D", "1989", False)],
        "explanation": "O'zbekiston 1991-yil 31-avgustda mustaqilligini e'lon qildi",
        "difficulty": "easy"
    },
    {
        "text": "Amir Temur qaysi yili tug'ilgan?",
        "options": [("A", "1336", True), ("B", "1340", False), ("C", "1330", False), ("D", "1370", False)],
        "explanation": "Amir Temur 1336-yil 9-aprelda Kesh (Shahrisabz)da tug'ilgan",
        "difficulty": "medium"
    },
    {
        "text": "Al-Xorazmiy qaysi asarda algebra faniga asos soldi?",
        "options": [
            ("A", "Al-Kitob al-muxtasar fi hisob al-jabr val-muqobala", True),
            ("B", "Kitob ul-fihrist", False),
            ("C", "Qonun fit-tib", False),
            ("D", "Zafarnoma", False)
        ],
        "explanation": "Bu asar algebra fanining asoschisi hisoblangan",
        "difficulty": "hard"
    },
    {
        "text": "Birinchi O'zbekiston Konstitutsiyasi qachon qabul qilindi?",
        "options": [("A", "1992", True), ("B", "1991", False), ("C", "1993", False), ("D", "1990", False)],
        "explanation": "O'zbekiston Konstitutsiyasi 1992-yil 8-dekabrda qabul qilindi",
        "difficulty": "medium"
    },
    {
        "text": "Samarqandda Registon ansambli qachon qurilgan?",
        "options": [
            ("A", "XV-XVII asrlarda", True),
            ("B", "XIII-XIV asrlarda", False),
            ("C", "XI-XII asrlarda", False),
            ("D", "XVIII asrda", False)
        ],
        "explanation": "Registon ansambli XV-XVII asrlar davomida qurilgan",
        "difficulty": "medium"
    },
]

FIZIKA_QUESTIONS = [
    {
        "text": "Nyutonning birinchi qonuni nimani ifodalaydi?",
        "options": [
            ("A", "Inersiya qonuni", True),
            ("B", "Kuch va tezlanish qonuni", False),
            ("C", "Harakat miqdori qonuni", False),
            ("D", "Energiya saqlanish qonuni", False)
        ],
        "explanation": "Birinchi qonun — inersiya qonuni: jism tashqi kuch ta'sirisiz turg'un holatini yoki to'g'ri chiziqli harakatini saqlab qoladi",
        "difficulty": "easy"
    },
    {
        "text": "Yorug'likning vakuumdagi tezligi taxminan qancha?",
        "options": [
            ("A", "3×10⁸ m/s", True),
            ("B", "3×10⁶ m/s", False),
            ("C", "3×10¹⁰ m/s", False),
            ("D", "3×10⁵ m/s", False)
        ],
        "explanation": "c ≈ 3×10⁸ m/s — yorug'likning vakuumdagi tezligi",
        "difficulty": "easy"
    },
    {
        "text": "Ohm qonuni bo'yicha: I = ?",
        "options": [("A", "U/R", True), ("B", "U×R", False), ("C", "R/U", False), ("D", "U-R", False)],
        "explanation": "Ohm qonuni: tok kuchlanmaga to'g'ri, qarshilikka teskari proporsional",
        "difficulty": "easy"
    },
    {
        "text": "10 kg massali jismga 5 N kuch ta'sir etsa, tezlanish qancha bo'ladi?",
        "options": [("A", "0.5 m/s²", True), ("B", "50 m/s²", False), ("C", "2 m/s²", False), ("D", "15 m/s²", False)],
        "explanation": "F = ma → a = F/m = 5/10 = 0.5 m/s²",
        "difficulty": "medium"
    },
    {
        "text": "Transformatorda U₁/U₂ = ?",
        "options": [("A", "n₁/n₂", True), ("B", "n₂/n₁", False), ("C", "n₁×n₂", False), ("D", "n₁+n₂", False)],
        "explanation": "Transformator qoidasi: kuchlanmalar nisbati o'ramlar nisbatiga teng",
        "difficulty": "hard"
    },
]

INGLIZ_QUESTIONS = [
    {
        "text": "Choose the correct form: 'She ___ to school every day.'",
        "options": [("A", "goes", True), ("B", "go", False), ("C", "going", False), ("D", "went", False)],
        "explanation": "3rd person singular present simple — 'goes'",
        "difficulty": "easy"
    },
    {
        "text": "What is the past tense of 'write'?",
        "options": [("A", "wrote", True), ("B", "writed", False), ("C", "written", False), ("D", "writ", False)],
        "explanation": "Write — wrote — written (irregular verb)",
        "difficulty": "easy"
    },
    {
        "text": "'I ___ here since 2020.' — correct form?",
        "options": [
            ("A", "have lived", True),
            ("B", "live", False),
            ("C", "lived", False),
            ("D", "am living", False)
        ],
        "explanation": "Present Perfect with 'since' — have + V3",
        "difficulty": "medium"
    },
    {
        "text": "Which sentence is in Passive Voice?",
        "options": [
            ("A", "The book was written by him.", True),
            ("B", "He wrote the book.", False),
            ("C", "He is writing the book.", False),
            ("D", "He writes the book.", False)
        ],
        "explanation": "Passive voice: be + V3",
        "difficulty": "medium"
    },
    {
        "text": "Choose the correct conditional: 'If I ___ rich, I would travel the world.'",
        "options": [("A", "were", True), ("B", "am", False), ("C", "was", False), ("D", "be", False)],
        "explanation": "Second conditional (unreal present): If + past subjunctive (were)",
        "difficulty": "hard"
    },
]

SUBJECT_QUESTIONS_MAP = {
    "MATEMATIKA": MATEMATIKA_QUESTIONS,
    "ONA_TILI":   ONA_TILI_QUESTIONS,
    "TARIX":      TARIX_QUESTIONS,
    "FIZIKA":     FIZIKA_QUESTIONS,
    "INGLIZ":     INGLIZ_QUESTIONS,
}

TOPIC_MAP = {
    "MATEMATIKA": ["Algebra", "Geometriya", "Trigonometriya", "Funksiyalar", "Analiz"],
    "ONA_TILI":   ["So'z turkumlari", "Sintaksis", "Imlo", "Morfologiya", "Uslubiyat"],
    "TARIX":      ["Qadimgi davr", "O'rta asrlar", "Yangi davr", "Mustaqillik davri", "Buyuk shaxslar"],
    "FIZIKA":     ["Mexanika", "Termodinamika", "Elektrodinamika", "Optika", "Kvant fizikasi"],
    "KIMYO":      ["Anorganik kimyo", "Organik kimyo", "Reaksiyalar", "Davriy jadval"],
    "BIOLOGIYA":  ["Botanika", "Zoologiya", "Anatomiya", "Genetika", "Ekologiya"],
    "GEOGRAFIYA": ["Fizik geografiya", "Iqtisodiy geografiya", "O'zbekiston geografiyasi"],
    "INGLIZ":     ["Grammar", "Vocabulary", "Reading", "Listening", "Writing"],
    "INFORMATIKA":["Algoritm", "Dasturlash", "MS Office", "Internet", "Ma'lumotlar bazasi"],
    "ADABIYOT":   ["O'zbek adabiyoti", "Jahon adabiyoti", "Mumtoz adabiyot", "Zamonaviy adabiyot"],
}

EXAM_CONFIGS = [
    {
        "name": "To'liq DTM imtihoni (2024)",
        "exam_type": "full_exam",
        "duration_minutes": 180,
        "description": "Haqiqiy DTM formatidagi to'liq imtihon: 3 majburiy + 2 asosiy fan",
    },
    {
        "name": "Tezkor mashq (30 savol)",
        "exam_type": "practice",
        "duration_minutes": 60,
        "description": "Tez mashq qilish uchun 30 ta savol",
    },
]


class Command(BaseCommand):
    help = 'DTM platformasi uchun namuna ma\'lumotlar yuklash'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Mavjud ma\'lumotlarni o\'chirib yangilarini qo\'shish',
        )

    def handle(self, *args, **options):
        if options['reset']:
            self.stdout.write(self.style.WARNING('⚠️  Eski ma\'lumotlar o\'chirilmoqda...'))
            Question.objects.all().delete()
            Topic.objects.all().delete()
            Subject.objects.all().delete()

        self.stdout.write(self.style.SUCCESS('\n🚀 DTM ma\'lumotlari yuklanmoqda...\n'))
        self._create_subjects()
        self._create_topics()
        self._create_questions()
        self._create_exam_configs()
        self._create_admin_user()
        self._create_sample_users()
        self.stdout.write(self.style.SUCCESS('\n✅ Barcha ma\'lumotlar muvaffaqiyatli yuklandi!\n'))

    def _create_subjects(self):
        from django.core.management import call_command
        call_command('loaddata', 'subjects.json', app_label='subjects', verbosity=0)
        self.stdout.write(f'  ✓ {Subject.objects.count()} ta fan yaratildi')

    def _create_topics(self):
        count = 0
        for subject_code, topic_names in TOPIC_MAP.items():
            try:
                subject = Subject.objects.get(code=subject_code)
                for i, name in enumerate(topic_names):
                    Topic.objects.get_or_create(
                        subject=subject,
                        name=name,
                        defaults={'order': i + 1}
                    )
                    count += 1
            except Subject.DoesNotExist:
                pass
        self.stdout.write(f'  ✓ {count} ta mavzu yaratildi')

    def _create_questions(self):
        count = 0
        labels = ['A', 'B', 'C', 'D']
        for subject_code, questions_data in SUBJECT_QUESTIONS_MAP.items():
            try:
                subject = Subject.objects.get(code=subject_code)
                topics = list(subject.topics.all())
                for q_data in questions_data:
                    q, created = Question.objects.get_or_create(
                        subject=subject,
                        text=q_data['text'],
                        defaults={
                            'difficulty':   q_data['difficulty'],
                            'explanation':  q_data.get('explanation', ''),
                            'topic':        random.choice(topics) if topics else None,
                        }
                    )
                    if created:
                        for label, text, is_correct in q_data['options']:
                            Option.objects.create(
                                question=q,
                                label=label,
                                text=text,
                                is_correct=is_correct
                            )
                        count += 1
                # Fan savollar sonini yangilash
                subject.total_questions = subject.questions.filter(is_active=True).count()
                subject.save(update_fields=['total_questions'])
            except Subject.DoesNotExist:
                pass
        self.stdout.write(f'  ✓ {count} ta savol yaratildi')

    def _create_exam_configs(self):
        for cfg_data in EXAM_CONFIGS:
            cfg, created = ExamConfig.objects.get_or_create(
                name=cfg_data['name'],
                defaults={
                    'exam_type':         cfg_data['exam_type'],
                    'duration_minutes':  cfg_data['duration_minutes'],
                    'description':       cfg_data['description'],
                }
            )
            if created and cfg_data['exam_type'] == 'full_exam':
                # Majburiy fanlar
                for sub_code, count in [('ONA_TILI', 10), ('MATEMATIKA', 10), ('TARIX', 10)]:
                    try:
                        sub = Subject.objects.get(code=sub_code)
                        ExamConfigSubject.objects.create(
                            config=cfg, subject=sub,
                            question_count=count, is_mandatory=True
                        )
                    except Subject.DoesNotExist:
                        pass
        self.stdout.write(f'  ✓ {ExamConfig.objects.count()} ta imtihon konfiguratsiyasi yaratildi')

    def _create_admin_user(self):
        if not User.objects.filter(email='admin@dtm.uz').exists():
            admin = User.objects.create_superuser(
                email='admin@dtm.uz',
                username='admin',
                password='admin123!',
                first_name='DTM',
                last_name='Admin',
            )
            UserStats.objects.get_or_create(user=admin)
            self.stdout.write('  ✓ Admin yaratildi: admin@dtm.uz / admin123!')
        else:
            self.stdout.write('  → Admin allaqachon mavjud')

    def _create_sample_users(self):
        sample_users = [
            {'email': 'ali@test.uz',     'username': 'ali_karimov',   'first_name': 'Ali',     'last_name': 'Karimov',   'region': 'tashkent'},
            {'email': 'malika@test.uz',  'username': 'malika_r',      'first_name': 'Malika',  'last_name': 'Rahimova',  'region': 'samarkand'},
            {'email': 'jasur@test.uz',   'username': 'jasur_t',       'first_name': 'Jasur',   'last_name': 'Toshmatov', 'region': 'fergana'},
        ]
        count = 0
        for u in sample_users:
            user, created = User.objects.get_or_create(
                email=u['email'],
                defaults={**u, 'is_active': True}
            )
            if created:
                user.set_password('test123!')
                user.save()
                UserStats.objects.get_or_create(user=user)
                count += 1
        self.stdout.write(f'  ✓ {count} ta namuna foydalanuvchi yaratildi')
        self.stdout.write('  → Test foydalanuvchi: ali@test.uz / test123!')
