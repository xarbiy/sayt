import { useState } from 'react'
import { Link, useNavigate, useLocation } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { z } from 'zod'
import { zodResolver } from '@hookform/resolvers/zod'
import { Eye, EyeOff, Mail, Lock } from 'lucide-react'
import { useAuth } from '@/hooks/useAuth'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import toast from 'react-hot-toast'
import { AxiosError } from 'axios'

const schema = z.object({
  email:    z.string().email('Email noto\'g\'ri formatda'),
  password: z.string().min(6, 'Parol kamida 6 ta belgi bo\'lishi kerak'),
})
type FormData = z.infer<typeof schema>

export default function LoginPage() {
  const { login } = useAuth()
  const navigate   = useNavigate()
  const location   = useLocation()
  const from       = (location.state as any)?.from?.pathname || '/dashboard'
  const [showPw, setShowPw] = useState(false)

  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<FormData>({
    resolver: zodResolver(schema),
  })

  const onSubmit = async (data: FormData) => {
    try {
      await login(data.email, data.password)
      toast.success('Xush kelibsiz! 👋')
      navigate(from, { replace: true })
    } catch (err) {
      const error = err as AxiosError<any>
      const msg = error.response?.data?.detail || 'Email yoki parol noto\'g\'ri'
      toast.error(msg)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center px-4 py-12">
      <div className="w-full max-w-md animate-slide-up">
        {/* Logo */}
        <div className="text-center mb-8">
          <Link to="/" className="inline-flex items-center gap-2.5 font-bold text-xl text-gray-900 mb-6">
            <div className="w-10 h-10 bg-primary-600 rounded-xl flex items-center justify-center">
              <span className="text-white font-black">D</span>
            </div>
            DTM Platform
          </Link>
          <h1 className="text-2xl font-bold text-gray-900 mt-4">Tizimga kirish</h1>
          <p className="text-gray-400 text-sm mt-1">Hisobingizga kiring va testlarni davom ettiring</p>
        </div>

        {/* Form */}
        <div className="bg-white rounded-3xl border border-gray-100 shadow-card-md p-6 sm:p-8">
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <Input
              label="Email"
              type="email"
              placeholder="email@example.com"
              leftIcon={<Mail size={16} />}
              error={errors.email?.message}
              {...register('email')}
            />
            <Input
              label="Parol"
              type={showPw ? 'text' : 'password'}
              placeholder="Parolingizni kiriting"
              leftIcon={<Lock size={16} />}
              rightIcon={
                <button type="button" onClick={() => setShowPw(!showPw)} className="hover:text-gray-600">
                  {showPw ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              }
              error={errors.password?.message}
              {...register('password')}
            />

            <Button type="submit" fullWidth loading={isSubmitting} size="lg" className="mt-2">
              Kirish
            </Button>
          </form>

          {/* Demo account hint */}
          <div className="mt-4 p-3 bg-blue-50 rounded-xl">
            <p className="text-xs text-blue-600 font-medium mb-1">🧪 Test hisob:</p>
            <p className="text-xs text-blue-500">Email: ali@test.uz | Parol: test123!</p>
          </div>
        </div>

        <p className="text-center text-sm text-gray-400 mt-4">
          Hisobingiz yo'qmi?{' '}
          <Link to="/register" className="text-primary-600 font-medium hover:underline">
            Ro'yxatdan o'ting
          </Link>
        </p>
      </div>
    </div>
  )
}
