import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { useAuth } from '@/hooks/useAuth'
import { authService } from '@/services/auth.service'
import { Card, CardHeader, CardTitle } from '@/components/ui/Card'
import { Input } from '@/components/ui/Input'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { ProgressBar } from '@/components/ui/ProgressBar'
import { REGIONS, formatDate } from '@/utils/format'
import { User, Lock, BarChart2, Calendar, MapPin, School, Target } from 'lucide-react'
import toast from 'react-hot-toast'
import { AxiosError } from 'axios'

const profileSchema = z.object({
  first_name:         z.string().min(2),
  last_name:          z.string().min(2),
  phone:              z.string().optional(),
  region:             z.string().optional(),
  school:             z.string().optional(),
  target_university:  z.string().optional(),
  target_direction:   z.string().optional(),
})
type ProfileForm = z.infer<typeof profileSchema>

const pwSchema = z.object({
  old_password:  z.string().min(1, 'Eski parolni kiriting'),
  new_password:  z.string().min(8, 'Kamida 8 ta belgi'),
  new_password2: z.string(),
}).refine(d => d.new_password === d.new_password2, {
  message: 'Parollar mos kelmadi', path: ['new_password2']
})
type PwForm = z.infer<typeof pwSchema>

export default function ProfilePage() {
  const { user, updateUser, fetchProfile } = useAuth()
  const [activeTab, setActiveTab] = useState<'profile' | 'stats' | 'password'>('profile')

  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<ProfileForm>({
    resolver: zodResolver(profileSchema),
    defaultValues: {
      first_name:        user?.first_name || '',
      last_name:         user?.last_name  || '',
      phone:             user?.phone      || '',
      region:            user?.region     || '',
      school:            user?.school     || '',
      target_university: user?.target_university || '',
      target_direction:  user?.target_direction  || '',
    },
  })

  const { register: pwReg, handleSubmit: pwSubmit, reset: pwReset,
    formState: { errors: pwErrors, isSubmitting: pwLoading } } = useForm<PwForm>({
    resolver: zodResolver(pwSchema),
  })

  const onProfileSave = async (data: ProfileForm) => {
    try {
      const updated = await authService.updateProfile(data)
      updateUser(updated)
      toast.success('Profil saqlandi ✓')
    } catch {
      toast.error('Xatolik yuz berdi')
    }
  }

  const onPasswordChange = async (data: PwForm) => {
    try {
      await authService.changePassword(data.old_password, data.new_password, data.new_password2)
      toast.success('Parol o\'zgartirildi ✓')
      pwReset()
    } catch (err) {
      const e = err as AxiosError<any>
      toast.error(e.response?.data?.error || 'Xatolik yuz berdi')
    }
  }

  const stats = user?.stats

  return (
    <div className="space-y-6 animate-fade-in max-w-2xl mx-auto">
      {/* Header */}
      <div className="flex items-center gap-4">
        <div className="w-16 h-16 rounded-2xl bg-primary-100 flex items-center justify-center text-2xl font-bold text-primary-700 flex-shrink-0">
          {user?.avatar ? (
            <img src={user.avatar} alt="" className="w-16 h-16 rounded-2xl object-cover" />
          ) : (
            `${user?.first_name?.[0]}${user?.last_name?.[0]}`
          )}
        </div>
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-xl font-bold text-gray-900">{user?.full_name}</h1>
            {user?.is_premium && <Badge variant="warning">⭐ Premium</Badge>}
          </div>
          <p className="text-gray-400 text-sm">@{user?.username}</p>
          <p className="text-gray-400 text-xs mt-0.5">
            <Calendar size={11} className="inline mr-1" />
            Qo'shilgan: {user?.date_joined ? formatDate(user.date_joined) : '—'}
          </p>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 bg-gray-100 p-1 rounded-xl">
        {([
          { id: 'profile', label: 'Profil', icon: User },
          { id: 'stats',   label: 'Statistika', icon: BarChart2 },
          { id: 'password',label: 'Parol', icon: Lock },
        ] as const).map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            onClick={() => setActiveTab(id)}
            className={`flex-1 flex items-center justify-center gap-1.5 py-2 px-3 rounded-lg text-sm font-medium transition-colors ${
              activeTab === id ? 'bg-white text-gray-900 shadow-card' : 'text-gray-500 hover:text-gray-700'
            }`}
          >
            <Icon size={14} /> {label}
          </button>
        ))}
      </div>

      {/* Profile tab */}
      {activeTab === 'profile' && (
        <Card>
          <form onSubmit={handleSubmit(onProfileSave)} className="space-y-4">
            <div className="grid grid-cols-2 gap-3">
              <Input label="Ism" error={errors.first_name?.message} {...register('first_name')} />
              <Input label="Familiya" error={errors.last_name?.message} {...register('last_name')} />
            </div>
            <Input label="Telefon" placeholder="+998901234567" leftIcon={<span className="text-xs">📞</span>} {...register('phone')} />
            <div className="flex flex-col gap-1.5">
              <label className="text-sm font-medium text-gray-700">
                <MapPin size={13} className="inline mr-1" />Viloyat
              </label>
              <select className="w-full rounded-xl border border-gray-200 px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-primary-500" {...register('region')}>
                <option value="">Tanlang...</option>
                {Object.entries(REGIONS).map(([v, l]) => (
                  <option key={v} value={v}>{l}</option>
                ))}
              </select>
            </div>
            <Input label="Maktab / Kollej" placeholder="1-sonli maktab" leftIcon={<School size={14} />} {...register('school')} />
            <Input label="Maqsad universitet" placeholder="ToshDTU, NamMPI..." leftIcon={<Target size={14} />} {...register('target_university')} />
            <Input label="Maqsad yo'nalish" placeholder="Dasturiy injiniring..." {...register('target_direction')} />
            <Button type="submit" fullWidth loading={isSubmitting}>Saqlash</Button>
          </form>
        </Card>
      )}

      {/* Stats tab */}
      {activeTab === 'stats' && (
        <div className="space-y-4">
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
            {[
              { label: 'Jami testlar',    value: user?.total_tests ?? 0 },
              { label: "O'rtacha ball",   value: user?.average_score ?? 0 },
              { label: 'Eng yuqori ball', value: user?.best_score ?? 0 },
              { label: 'Jami savollar',   value: stats?.total_questions ?? 0 },
              { label: "To'g'ri javoblar",value: stats?.correct_answers ?? 0 },
              { label: 'Aniqlik',         value: `${stats?.accuracy_percent ?? 0}%` },
            ].map(({ label, value }) => (
              <Card key={label} className="text-center">
                <p className="text-2xl font-extrabold text-gray-900">{value}</p>
                <p className="text-xs text-gray-400 mt-0.5">{label}</p>
              </Card>
            ))}
          </div>
          <Card>
            <CardHeader>
              <CardTitle>Streak (ketma-ket kunlar)</CardTitle>
              <span className="text-2xl">🔥</span>
            </CardHeader>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <p className="text-3xl font-extrabold text-orange-500">{stats?.current_streak ?? 0}</p>
                <p className="text-xs text-gray-400">Joriy seriya</p>
              </div>
              <div>
                <p className="text-3xl font-extrabold text-gray-700">{stats?.longest_streak ?? 0}</p>
                <p className="text-xs text-gray-400">Rekord</p>
              </div>
            </div>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle>Aniqlik</CardTitle>
              <span className="font-bold text-primary-600">{stats?.accuracy_percent ?? 0}%</span>
            </CardHeader>
            <ProgressBar value={stats?.accuracy_percent ?? 0} size="lg" showLabel />
          </Card>
        </div>
      )}

      {/* Password tab */}
      {activeTab === 'password' && (
        <Card>
          <form onSubmit={pwSubmit(onPasswordChange)} className="space-y-4">
            <Input label="Joriy parol" type="password" error={pwErrors.old_password?.message} {...pwReg('old_password')} />
            <Input label="Yangi parol" type="password" error={pwErrors.new_password?.message} hint="Kamida 8 ta belgi" {...pwReg('new_password')} />
            <Input label="Yangi parolni tasdiqlang" type="password" error={pwErrors.new_password2?.message} {...pwReg('new_password2')} />
            <Button type="submit" fullWidth loading={pwLoading}>Parolni o'zgartirish</Button>
          </form>
        </Card>
      )}
    </div>
  )
}
