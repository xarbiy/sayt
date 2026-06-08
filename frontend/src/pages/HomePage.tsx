import { Link } from 'react-router-dom'
import { ArrowRight, BookOpen, Clock, BarChart2, Trophy, CheckCircle, Star } from 'lucide-react'
import { useAuth } from '@/hooks/useAuth'
import { Button } from '@/components/ui/Button'

const FEATURES = [
  { icon: BookOpen, title: 'Haqiqiy DTM formati',    desc: '3 majburiy + 2 asosiy fan, 90 ta savol',         color: '#3b82f6' },
  { icon: Clock,    title: 'Taymer bilan imtihon',   desc: '3 soatlik real imtihon simulyatsiyasi',           color: '#8b5cf6' },
  { icon: BarChart2,title: 'Progress kuzatish',      desc: "Har bir testdan so'ng batafsil tahlil",          color: '#10b981' },
  { icon: Trophy,   title: 'Reyting tizimi',         desc: "O'zingizni boshqalar bilan solishtiring",        color: '#f59e0b' },
]

const SUBJECTS = [
  { icon: '📖', name: 'Ona tili',         type: 'Majburiy', color: '#10b981' },
  { icon: '🔢', name: 'Matematika',       type: 'Majburiy', color: '#3b82f6' },
  { icon: '🏛️', name: "O'zbekiston tarixi", type: 'Majburiy', color: '#f59e0b' },
  { icon: '⚡', name: 'Fizika',           type: 'Asosiy',   color: '#8b5cf6' },
  { icon: '🧪', name: 'Kimyo',            type: 'Asosiy',   color: '#ec4899' },
  { icon: '🌿', name: 'Biologiya',        type: 'Asosiy',   color: '#059669' },
  { icon: '🌍', name: 'Geografiya',       type: 'Asosiy',   color: '#0ea5e9' },
  { icon: '🇬🇧', name: 'Ingliz tili',     type: 'Asosiy',   color: '#1d4ed8' },
]

const STATS = [
  { value: '10+',   label: 'Fan'             },
  { value: '500+',  label: 'Savol'           },
  { value: '189',   label: 'Maksimal ball'   },
  { value: '3 soat',label: 'Imtihon vaqti'  },
]

export default function HomePage() {
  const { isAuthenticated } = useAuth()

  return (
    <div className="animate-fade-in">

      {/* ── Hero ─────────────────────────────────────────────────────────── */}
      <section className="py-12 sm:py-20 text-center">
        <div className="inline-flex items-center gap-2 px-3 py-1 bg-primary-50 text-primary-700 rounded-full text-sm font-medium mb-6">
          <Star size={14} className="fill-primary-500" />
          DTM 2024 — Haqiqiy format
        </div>
        <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold text-gray-900 mb-5 leading-tight">
          DTM imtihoniga<br />
          <span className="text-primary-600">ishonch bilan</span> tayyorlaning
        </h1>
        <p className="text-lg text-gray-500 max-w-xl mx-auto mb-8 leading-relaxed">
          Haqiqiy DTM formatidagi testlar, batafsil tahlil va progress kuzatish.
          <br className="hidden sm:block" />
          Maqsadingizga erishdingizmi — biz ko'rasiz.
        </p>
        <div className="flex flex-col sm:flex-row items-center justify-center gap-3">
          {isAuthenticated ? (
            <>
              <Link to="/tests">
                <Button size="lg" className="gap-2">
                  Test boshlash <ArrowRight size={18} />
                </Button>
              </Link>
              <Link to="/dashboard">
                <Button size="lg" variant="outline">Dashboard</Button>
              </Link>
            </>
          ) : (
            <>
              <Link to="/register">
                <Button size="lg" className="gap-2">
                  Bepul boshlash <ArrowRight size={18} />
                </Button>
              </Link>
              <Link to="/login">
                <Button size="lg" variant="outline">Kirish</Button>
              </Link>
            </>
          )}
        </div>

        {/* Stats strip */}
        <div className="mt-14 grid grid-cols-2 sm:grid-cols-4 gap-4 max-w-2xl mx-auto">
          {STATS.map((s) => (
            <div key={s.label} className="bg-white rounded-2xl border border-gray-100 shadow-card py-4">
              <div className="text-2xl font-extrabold text-primary-600">{s.value}</div>
              <div className="text-xs text-gray-400 mt-0.5">{s.label}</div>
            </div>
          ))}
        </div>
      </section>

      {/* ── Features ─────────────────────────────────────────────────────── */}
      <section className="py-10">
        <h2 className="text-2xl font-bold text-gray-900 text-center mb-2">Nima uchun DTM Platform?</h2>
        <p className="text-gray-400 text-center mb-8 text-sm">Real imtihon tajribasi bilan tayyorlaning</p>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {FEATURES.map(({ icon: Icon, title, desc, color }) => (
            <div key={title}
              className="bg-white rounded-2xl border border-gray-100 shadow-card p-5 hover:shadow-card-md transition-shadow">
              <div className="w-11 h-11 rounded-xl flex items-center justify-center mb-3"
                style={{ backgroundColor: `${color}18` }}>
                <Icon size={22} style={{ color }} />
              </div>
              <h3 className="font-semibold text-gray-900 mb-1">{title}</h3>
              <p className="text-sm text-gray-400 leading-relaxed">{desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ── Subjects ─────────────────────────────────────────────────────── */}
      <section className="py-10">
        <h2 className="text-2xl font-bold text-gray-900 text-center mb-2">Fanlar</h2>
        <p className="text-gray-400 text-center mb-8 text-sm">Barcha DTM fanlari bo'yicha testlar mavjud</p>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
          {SUBJECTS.map(({ icon, name, type, color }) => (
            <div key={name}
              className="bg-white rounded-2xl border border-gray-100 shadow-card p-4 flex items-center gap-3 hover:shadow-card-md transition-shadow">
              <span className="text-2xl">{icon}</span>
              <div>
                <p className="font-medium text-gray-900 text-sm">{name}</p>
                <p className="text-xs mt-0.5 font-medium" style={{ color }}>{type}</p>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* ── How it works ─────────────────────────────────────────────────── */}
      <section className="py-10">
        <h2 className="text-2xl font-bold text-gray-900 text-center mb-8">Qanday ishlaydi?</h2>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-6 max-w-3xl mx-auto">
          {[
            { step: '1', title: "Ro'yxatdan o'ting", desc: 'Bepul hisob yarating', icon: '👤' },
            { step: '2', title: 'Test tanlang',      desc: 'Fanlarni tanlang va imtihon boshlang', icon: '📝' },
            { step: '3', title: 'Natijani ko\'ring', desc: "Ball va tahlilni ko'ring", icon: '📊' },
          ].map(({ step, title, desc, icon }) => (
            <div key={step} className="text-center">
              <div className="w-14 h-14 bg-primary-600 text-white rounded-2xl flex items-center justify-center text-2xl mx-auto mb-3">
                {icon}
              </div>
              <div className="text-xs text-primary-500 font-semibold mb-1">QADAM {step}</div>
              <h3 className="font-semibold text-gray-900 mb-1">{title}</h3>
              <p className="text-sm text-gray-400">{desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ── CTA ──────────────────────────────────────────────────────────── */}
      {!isAuthenticated && (
        <section className="py-10">
          <div className="bg-gradient-to-r from-primary-600 to-primary-700 rounded-3xl p-8 sm:p-12 text-center text-white">
            <h2 className="text-2xl sm:text-3xl font-bold mb-3">Bugun boshlang!</h2>
            <p className="text-primary-100 mb-6 text-sm sm:text-base">
              Minglab o'quvchilar bilan birga DTM imtihoniga tayyorlaning
            </p>
            <Link to="/register">
              <Button variant="secondary" size="lg" className="bg-white text-primary-700 hover:bg-primary-50">
                Bepul ro'yxatdan o'tish <ArrowRight size={18} />
              </Button>
            </Link>
          </div>
        </section>
      )}
    </div>
  )
}
