import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { Eye, EyeOff, Mail, Lock, User, AtSign } from 'lucide-react'
import { useAuth } from '@/hooks/useAuth'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { REGIONS } from '@/utils/format'
import toast from 'react-hot-toast'
import { AxiosError } from 'axios'

const schema = z.object({
  first_name: z.string().min(2, 'Ism kamida 2 ta harf'),
  last_name:  z.string().min(2, 'Familiya kamida 2 ta harf'),
  username:   z.string().min(3, 'Username kamida 3 ta belgi').regex(/^[a-zA-Z0-9_]+$/, 'Faqat harf, raqam va _'),
  email:      z.string().email('Email noto\'g\'ri'),
  region:     z.string().optional(),
  password:   z.string().min(8, 'Parol kamida 8 ta belgi'),
  password2:  z.string(),
}).refine((d) => d.password === d.password2, {
  message: 'Parollar mos kelmadi',
  path: ['password2'],
})
type FormData = z.infer<typeof schema>

export default function RegisterPage() {
  const { register: authRegister } = useAuth()
  const navigate = useNavigate()
  const [showPw, setShowPw] = useState(false)
  const [step, setStep] = useState<1 | 2>(1)

  const { register, handleSubmit, trigger, formState: { errors, isSubmitting } } = useForm<FormData>({
    resolver: zodResolver(schema),
  })

  const goNext = async () => {
    const valid = await trigger(['first_name', 'last_name', 'username', 'email'])
    if (valid) setStep(2)
  }

  const onSubmit = async (data: FormData) => {
    try {
      await authRegister(data)
      toast.success('Muvaffaqiyatli ro\'yxatdan o\'tdingiz! 🎉')
      navigate('/dashboard')
    } catch (err) {
      const error = err as AxiosError<any>
      const errData = error.response?.data
      if (errData?.email)    toast.error(`Email: ${errData.email[0]}`)
      else if (errData?.username) toast.error(`Username: ${errData.username[0]}`)
      else toast.error('Xatolik yuz berdi. Qaytadan urinib ko\'ring')
      setStep(1)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-md animate-slide-up">
        {/* Logo */}
        <div className="text-center mb-8">
          <Link to="/" className="inline-flex items-center gap-2.5 font-bold text-xl text-gray-900">
            <div className="w-10 h-10 bg-primary-600 rounded-xl flex items-center justify-center">
              <span className="text-white font-black">D</span>
            </div>
            DTM Platform
          </Link>
          <h1 className="text-2xl font-bold text-gray-900 mt-4">Ro'yxatdan o'tish</h1>
          <p className="text-gray-400 text-sm mt-1">Bepul hisob yarating va test boshlang</p>
        </div>

        {/* Step indicator */}
        <div className="flex items-center gap-2 mb-6">
          {[1, 2].map((s) => (
            <div key={s} className="flex items-center gap-2 flex-1">
              <div className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold transition-colors ${
                step >= s ? 'bg-primary-600 text-white' : 'bg-gray-200 text-gray-400'
              }`}>
                {s}
              </div>
              <span className={`text-xs ${step >= s ? 'text-primary-600 font-medium' : 'text-gray-400'}`}>
                {s === 1 ? 'Shaxsiy' : 'Parol'}
              </span>
              {s < 2 && <div className={`flex-1 h-0.5 rounded ${step > s ? 'bg-primary-400' : 'bg-gray-200'}`} />}
            </div>
          ))}
        </div>

        <div className="bg-white rounded-3xl border border-gray-100 shadow-card-md p-6 sm:p-8">
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">

            {step === 1 && (
              <>
                <div className="grid grid-cols-2 gap-3">
                  <Input
                    label="Ism"
                    placeholder="Ali"
                    leftIcon={<User size={15} />}
                    error={errors.first_name?.message}
                    {...register('first_name')}
                  />
                  <Input
                    label="Familiya"
                    placeholder="Karimov"
                    error={errors.last_name?.message}
                    {...register('last_name')}
                  />
                </div>
                <Input
                  label="Username"
                  placeholder="ali_karimov"
                  leftIcon={<AtSign size={15} />}
                  error={errors.username?.message}
                  hint="Faqat lotin harflari, raqamlar va _"
                  {...register('username')}
                />
                <Input
                  label="Email"
                  type="email"
                  placeholder="email@example.com"
                  leftIcon={<Mail size={15} />}
                  error={errors.email?.message}
                  {...register('email')}
                />
                <div className="flex flex-col gap-1.5">
                  <label className="text-sm font-medium text-gray-700">Viloyat (ixtiyoriy)</label>
                  <select
                    className="w-full rounded-xl border border-gray-200 px-4 py-2.5 text-sm text-gray-900 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
                    {...register('region')}
                  >
                    <option value="">Tanlang...</option>
                    {Object.entries(REGIONS).map(([val, label]) => (
                      <option key={val} value={val}>{label}</option>
                    ))}
                  </select>
                </div>
                <Button type="button" onClick={goNext} fullWidth size="lg" className="mt-2">
                  Keyingisi →
                </Button>
              </>
            )}

            {step === 2 && (
              <>
                <Input
                  label="Parol"
                  type={showPw ? 'text' : 'password'}
                  placeholder="Kamida 8 ta belgi"
                  leftIcon={<Lock size={15} />}
                  rightIcon={
                    <button type="button" onClick={() => setShowPw(!showPw)} className="hover:text-gray-600">
                      {showPw ? <EyeOff size={15} /> : <Eye size={15} />}
                    </button>
                  }
                  error={errors.password?.message}
                  {...register('password')}
                />
                <Input
                  label="Parolni tasdiqlang"
                  type={showPw ? 'text' : 'password'}
                  placeholder="Parolni qaytaring"
                  leftIcon={<Lock size={15} />}
                  error={errors.password2?.message}
                  {...register('password2')}
                />

                <div className="flex gap-3 mt-2">
                  <Button type="button" variant="outline" onClick={() => setStep(1)} size="lg" className="flex-1">
                    ← Orqaga
                  </Button>
                  <Button type="submit" loading={isSubmitting} size="lg" className="flex-1">
                    Yaratish ✓
                  </Button>
                </div>
              </>
            )}
          </form>
        </div>

        <p className="text-center text-sm text-gray-400 mt-4">
          Hisobingiz bormi?{' '}
          <Link to="/login" className="text-primary-600 font-medium hover:underline">Kirish</Link>
        </p>
      </div>
    </div>
  )
}
