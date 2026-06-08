# 🎓 DTM Platform — Uzbekiston DTM imtihonlariga tayyorgarlik

> **Real DTM formati** bilan onlayn test topshiring, natijalarni tahlil qiling va universitetga kirish ballingizni oshiring.

![Stack](https://img.shields.io/badge/Django-4.2-green?logo=django)
![Stack](https://img.shields.io/badge/React-18-blue?logo=react)
![Stack](https://img.shields.io/badge/PostgreSQL-15-blue?logo=postgresql)
![Stack](https://img.shields.io/badge/Tailwind-3.4-38bdf8?logo=tailwindcss)
![Stack](https://img.shields.io/badge/Docker-ready-2496ED?logo=docker)

---

## 📋 Mundarija

- [Loyiha haqida](#-loyiha-haqida)
- [Texnologiyalar](#-texnologiyalar)
- [Funksiyalar](#-funksiyalar)
- [Loyiha strukturasi](#-loyiha-strukturasi)
- [Tezkor ishga tushirish (Docker)](#-tezkor-ishga-tushirish-docker)
- [Qo'lda ishga tushirish](#-qolda-ishga-tushirish)
- [API endpointlar](#-api-endpointlar)
- [Test hisoblar](#-test-hisoblar)
- [Senior Developer maslahatlari](#-senior-developer-maslahatlari)

---

## 🎯 Loyiha haqida

DTM Platform — O'zbekiston universitetlariga kirish imtihoniga (DTM) tayyorgarlik ko'rish uchun to'liq yechim. Real imtihon formatini simulyatsiya qiladi va o'quvchilarga kuchli tahlil vositalari taqdim etadi.

### Asosiy xususiyatlar:
- **Haqiqiy DTM formati**: 3 majburiy + 2 asosiy fan, 90 ta savol, 3 soat
- **Real taimer**: Imtihon vaqtini avtomatik nazorat qilish
- **Batafsil tahlil**: Har bir testdan keyin kuchli/zaif tomonlar tahlili
- **Reyting tizimi**: Barcha o'quvchilar orasida o'z o'rningizni biling
- **Streak tizimi**: Kunlik o'qish seriyasini kuzating

---

## 🛠 Texnologiyalar

### Backend
| Texnologiya | Versiya | Maqsad |
|-------------|---------|--------|
| Django | 4.2 | Web framework |
| Django REST Framework | 3.14 | REST API |
| SimpleJWT | 5.3 | JWT autentifikatsiya |
| PostgreSQL | 15 | Ma'lumotlar bazasi |
| Gunicorn | 21.2 | WSGI server |
| drf-spectacular | 0.26 | API dokumentatsiya |

### Frontend
| Texnologiya | Versiya | Maqsad |
|-------------|---------|--------|
| React | 18.2 | UI library |
| TypeScript | 5.2 | Type safety |
| Vite | 5.0 | Build tool |
| Tailwind CSS | 3.4 | Styling |
| Zustand | 4.4 | State management |
| TanStack Query | 5.14 | Server state |
| React Hook Form | 7.48 | Form management |
| Recharts | 2.10 | Grafiklar |

### DevOps
- **Docker** + **Docker Compose** — konteynerizatsiya
- **Nginx** — static fayl va reverse proxy
- **WhiteNoise** — Django static fayllar

---

## ✨ Funksiyalar

### 👤 Autentifikatsiya
- [x] Ro'yxatdan o'tish (2 bosqichli wizard)
- [x] Tizimga kirish (JWT)
- [x] Token yangilash (auto-refresh)
- [x] Tizimdan chiqish (token blacklist)
- [x] Profil tahrirlash
- [x] Parol o'zgartirish

### 📚 Fanlar
- [x] 10 ta fan (3 majburiy + 7 asosiy)
- [x] Mavzular bo'yicha tasnif
- [x] Har bir fan bo'yicha savollar soni

### 📝 Test tizimi
- [x] **Haqiqiy imtihon rejimi** — 3+2 fan, 90 savol, 3 soat
- [x] **Mashq rejimi** — ixtiyoriy fanlar, 30 savol
- [x] **Fan bo'yicha test** — bitta yoki bir necha fan
- [x] **Xatolarni qayta ishlash** — noto'g'ri javoblar bo'yicha
- [x] Real vaqt taymeri
- [x] Tasodifiy savollar
- [x] Savol sahifasi navigatsiyasi
- [x] Real-time javob saqlash (localStorage backup)

### 📊 Natijalar
- [x] Ball hisoblash (majburiy: 1.1, asosiy: 3.1)
- [x] To'g'ri/noto'g'ri/o'tkazilgan tahlil
- [x] Har bir fan bo'yicha natija
- [x] Javoblarni ko'rib chiqish + tushuntirish
- [x] Foiz va baho (A/B/C/D/F)

### 📈 Dashboard
- [x] Umumiy statistika
- [x] 7 kunlik grafik (Recharts)
- [x] Zaif mavzular tahlili
- [x] So'nggi testlar tarixi
- [x] Streak ko'rsatkichi 🔥

### 🏆 Reyting
- [x] Top 100 o'quvchilar
- [x] Podium (Top 3)
- [x] Viloyat bo'yicha ma'lumot

### ⚙️ Admin panel
- [x] Chiroyli Django admin (badge, rang kodlar)
- [x] Savollar boshqaruvi (inline variantlar)
- [x] Foydalanuvchilar statistikasi
- [x] Test sessiyalari monitoring

---

## 📁 Loyiha strukturasi

```
sayt/
├── backend/                    # Django backend
│   ├── dtm_project/            # Asosiy konfiguratsiya
│   │   ├── settings.py         # Settings (JWT, CORS, DTM_SETTINGS)
│   │   ├── urls.py             # Asosiy URL'lar
│   │   └── wsgi.py
│   ├── apps/
│   │   ├── accounts/           # Foydalanuvchilar
│   │   │   ├── models.py       # User, UserStats
│   │   │   ├── serializers.py  # Register, Login, Profile
│   │   │   ├── views.py        # Auth endpoints
│   │   │   ├── urls.py
│   │   │   └── admin.py
│   │   ├── subjects/           # Fanlar va savollar
│   │   │   ├── models.py       # Subject, Topic, Question, Option
│   │   │   ├── serializers.py
│   │   │   ├── views.py
│   │   │   ├── fixtures/       # Namuna ma'lumotlar
│   │   │   └── management/commands/seed_data.py
│   │   ├── tests/              # Test tizimi
│   │   │   ├── models.py       # ExamConfig, TestSession, TestAnswer
│   │   │   ├── services.py     # TestGeneratorService (business logic)
│   │   │   ├── views.py
│   │   │   └── urls.py
│   │   └── results/            # Natijalar
│   │       ├── models.py       # TestResult, SubjectResult, WeakTopic
│   │       ├── services.py     # ResultService
│   │       └── views.py
│   ├── requirements.txt
│   ├── manage.py
│   └── Dockerfile
│
├── frontend/                   # React + TypeScript
│   ├── src/
│   │   ├── types/index.ts      # TypeScript types
│   │   ├── services/           # API layer
│   │   │   ├── api.ts          # Axios + interceptors
│   │   │   ├── auth.service.ts
│   │   │   ├── test.service.ts
│   │   │   ├── subject.service.ts
│   │   │   └── result.service.ts
│   │   ├── store/              # Zustand stores
│   │   │   ├── auth.store.ts
│   │   │   └── test.store.ts
│   │   ├── hooks/              # Custom hooks
│   │   │   ├── useAuth.ts
│   │   │   └── useTimer.ts
│   │   ├── components/
│   │   │   ├── ui/             # Reusable UI (Button, Card, Input...)
│   │   │   └── layout/         # Navbar, Layout, ProtectedRoute
│   │   ├── pages/
│   │   │   ├── HomePage.tsx
│   │   │   ├── DashboardPage.tsx
│   │   │   ├── LeaderboardPage.tsx
│   │   │   ├── ProfilePage.tsx
│   │   │   ├── auth/
│   │   │   │   ├── LoginPage.tsx
│   │   │   │   └── RegisterPage.tsx
│   │   │   └── tests/
│   │   │       ├── TestsPage.tsx
│   │   │       ├── TestPage.tsx
│   │   │       └── ResultPage.tsx
│   │   ├── utils/
│   │   │   ├── cn.ts           # Tailwind class merger
│   │   │   └── format.ts       # Vaqt, rang, label formatlash
│   │   ├── App.tsx             # Routing
│   │   └── main.tsx
│   ├── tailwind.config.js
│   ├── vite.config.ts
│   ├── nginx.conf
│   └── Dockerfile
│
├── docker-compose.yml          # To'liq stack
├── docker-compose.dev.yml      # Faqat PostgreSQL
├── .env                        # Environment o'zgaruvchilar
└── README.md
```

---

## 🐳 Tezkor ishga tushirish (Docker)

Bu **eng oson** usul — faqat Docker kerak!

```bash
# 1. Repozitoriyni clone qiling
git clone https://github.com/xarbiy/sayt.git
cd sayt

# 2. Environment faylni sozlang
cp .env .env.local
# .env.local faylini tahrirlang (ixtiyoriy)

# 3. Barcha servislari ishga tushiring
docker-compose up --build

# 4. Brauzerda oching:
# Frontend:  http://localhost:3000
# Backend:   http://localhost:8000
# Admin:     http://localhost:8000/admin
# API Docs:  http://localhost:8000/api/docs
```

> **Birinchi ishga tushirishda** `seed_data` buyrug'i avtomatik bajariladi va namuna ma'lumotlar yuklanadi.

### Docker buyruqlari

```bash
# Fon rejimida ishga tushirish
docker-compose up -d

# Loglarni ko'rish
docker-compose logs -f backend
docker-compose logs -f frontend

# To'xtatish
docker-compose down

# Ma'lumotlar bilan birga o'chirish
docker-compose down -v

# Faqat backend qayta build
docker-compose up --build backend
```

---

## 🔧 Qo'lda ishga tushirish

### Talab qilinadigan dasturlar
- Python 3.11+
- Node.js 20+
- PostgreSQL 15+

---

### 1️⃣ PostgreSQL sozlash

```bash
# PostgreSQL'ga kiring
psql -U postgres

# Database va user yarating
CREATE DATABASE dtm_db;
CREATE USER dtm_user WITH PASSWORD 'dtm_password';
GRANT ALL PRIVILEGES ON DATABASE dtm_db TO dtm_user;
\q
```

Yoki Docker bilan faqat DB:
```bash
docker-compose -f docker-compose.dev.yml up -d
```

---

### 2️⃣ Backend (Django)

```bash
cd backend

# Virtual environment
python -m venv venv
source venv/bin/activate        # Linux/Mac
# venv\Scripts\activate          # Windows

# Kutubxonalar
pip install -r requirements.txt

# Environment
cp .env.example .env
# .env faylini tahrirlang

# Migratsiyalar
python manage.py migrate

# Namuna ma'lumotlar yuklash
python manage.py seed_data

# Ishga tushirish
python manage.py runserver
```

✅ Backend: `http://localhost:8000`
✅ Admin: `http://localhost:8000/admin`
✅ API Docs: `http://localhost:8000/api/docs`

---

### 3️⃣ Frontend (React)

```bash
cd frontend

# Dependencies
npm install

# Environment
cp .env.example .env
# VITE_API_URL=http://localhost:8000/api/v1

# Ishga tushirish
npm run dev
```

✅ Frontend: `http://localhost:3000`

---

## 🔌 API Endpointlar

### Auth
| Method | URL | Tavsif |
|--------|-----|--------|
| `POST` | `/api/v1/auth/register/` | Ro'yxatdan o'tish |
| `POST` | `/api/v1/auth/login/` | Kirish (JWT) |
| `POST` | `/api/v1/auth/logout/` | Chiqish |
| `POST` | `/api/v1/auth/token/refresh/` | Token yangilash |
| `GET/PATCH` | `/api/v1/auth/profile/` | Profil ko'rish/tahrirlash |
| `GET` | `/api/v1/auth/dashboard/` | Dashboard statistika |
| `GET` | `/api/v1/auth/leaderboard/` | Reyting |

### Fanlar
| Method | URL | Tavsif |
|--------|-----|--------|
| `GET` | `/api/v1/subjects/` | Barcha fanlar |
| `GET` | `/api/v1/subjects/mandatory/` | Majburiy fanlar |
| `GET` | `/api/v1/subjects/main/` | Asosiy fanlar |
| `GET` | `/api/v1/subjects/{id}/topics/` | Fan mavzulari |

### Testlar
| Method | URL | Tavsif |
|--------|-----|--------|
| `POST` | `/api/v1/tests/start/` | Test boshlash |
| `GET` | `/api/v1/tests/{id}/` | Test sessiyasi |
| `POST` | `/api/v1/tests/{id}/answer/` | Javob berish |
| `POST` | `/api/v1/tests/{id}/finish/` | Testni yakunlash |
| `GET` | `/api/v1/tests/{id}/result/` | Test natijasi |
| `GET` | `/api/v1/tests/history/` | Test tarixi |

### Natijalar
| Method | URL | Tavsif |
|--------|-----|--------|
| `GET` | `/api/v1/results/` | Natijalar tarixi |
| `GET` | `/api/v1/results/progress/` | Progress statistika |
| `GET` | `/api/v1/results/weak-topics/` | Zaif mavzular |
| `GET` | `/api/v1/results/daily/` | Kunlik faollik |

📖 **Swagger UI**: `http://localhost:8000/api/docs/`
📖 **ReDoc**: `http://localhost:8000/api/redoc/`

---

## 🔑 Test hisoblar

`seed_data` buyrug'i quyidagi hisoblarni yaratadi:

| Rol | Email | Parol |
|-----|-------|-------|
| **Admin** | admin@dtm.uz | admin123! |
| **Test foydalanuvchi 1** | ali@test.uz | test123! |
| **Test foydalanuvchi 2** | malika@test.uz | test123! |
| **Test foydalanuvchi 3** | jasur@test.uz | test123! |

---

## 🏗️ DTM Ball tizimi

| Fan turi | Savollar soni | Har bir to'g'ri javob |
|----------|--------------|----------------------|
| Majburiy (Ona tili, Matematika, Tarix) | 10 × 3 = 30 | **1.1 ball** |
| Asosiy fan 1 | 30 | **3.1 ball** |
| Asosiy fan 2 | 30 | **3.1 ball** |
| **Jami** | **90 savol** | **Maksimum: 189 ball** |

> 🎯 **O'tish bali**: 126 ball (66.7%)

---

## 💡 Senior Developer maslahatlari

### Hozirda yaxshi qilingan narsalar ✅
- **Service Layer pattern** — business logika viewdan ajratilgan (`TestGeneratorService`, `ResultService`)
- **Custom User model** — email asosidagi autentifikatsiya
- **JWT Blacklist** — logout da token bekor qilish
- **Denormalized fields** — tez o'qish uchun `total_score`, `correct_count` saqlash
- **DB Indexes** — tez-tez foydalaniladigan field'larda
- **Token auto-refresh** — axios interceptor bilan
- **LocalStorage backup** — test vaqtida javoblar yo'qolmasin
- **Lazy loading** — React sahifalari lazy import bilan

### Production'da qilish kerak bo'lganlar ⚠️

```
📌 1. CELERY + REDIS qo'shish
   - Reyting yangilashni background task qilish
   - Email xabarnomalar yuborish
   - Katta CSV import/export

📌 2. REDIS Cache
   - Leaderboard'ni cache qilish (har daqiqada o'zgarmaydi)
   - Subject list cache (nadir o'zgaradi)

📌 3. Rate Limiting
   - Login sahifasida brute-force himoyasi
   - API throttling (allaqachon DRF'da bor, sozlang)

📌 4. Sentry
   - Xatolarni monitoring qilish
   - Performance tracking

📌 5. PostgreSQL optimizatsiya
   - pg_stat_statements yoqish
   - Slow query log
   - Connection pooling (pgBouncer)

📌 6. Security
   - SECRET_KEY .env da, murakkab qiling
   - DEBUG=False production'da
   - HTTPS majburiy (SSL/TLS)
   - CSRF himoya

📌 7. Testing
   - pytest-django bilan unit testlar
   - API integration testlar
   - Frontend: Vitest + React Testing Library

📌 8. CI/CD
   - GitHub Actions: lint → test → build → deploy
   - Docker image versioning

📌 9. Monitoring
   - Prometheus + Grafana
   - Django health check endpoint

📌 10. Sms/Email verification
    - Ro'yxatdan o'tishda email tasdiqlash
    - Parol tiklash (SMS orqali)
```

### Arxitektura tavsiyalari

```python
# Hozirgi tuzilma — kichik-o'rta loyiha uchun yaxshi
Monolith (Django) + SPA (React)

# 100k+ foydalanuvchi bo'lganda ko'rib chiqing
- Django + Celery (async tasks)
- Redis (cache + message broker)
- CDN (media fayllar uchun)
- Read replicas (PostgreSQL)
```

---

## 🤝 Hissa qo'shish

1. Fork qiling
2. Feature branch yarating (`git checkout -b feature/yangi-funksiya`)
3. Commit qiling (`git commit -m 'feat: yangi funksiya qo'shildi'`)
4. Push qiling (`git push origin feature/yangi-funksiya`)
5. Pull Request oching

---

## 📄 Litsenziya

MIT License — bepul foydalaning, o'zgartiring va tarqating.

---

<div align="center">

**DTM Platform** — O'zbekiston talabalari uchun ❤️ bilan yaratildi

</div>
