import { useEffect, useCallback, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { testService } from '@/services/test.service'
import { useTestStore } from '@/store/test.store'
import { useTimer } from '@/hooks/useTimer'
import { Button } from '@/components/ui/Button'
import { ProgressBar } from '@/components/ui/ProgressBar'
import { PageLoader } from '@/components/ui/Spinner'
import { formatTime } from '@/utils/format'
import { cn } from '@/utils/cn'
import { ChevronLeft, ChevronRight, Flag, Clock } from 'lucide-react'
import toast from 'react-hot-toast'
import type { Question } from '@/types'

export default function TestPage() {
  const { sessionId } = useParams<{ sessionId: string }>()
  const navigate = useNavigate()
  const id = Number(sessionId)
  const [showConfirm, setShowConfirm] = useState(false)

  const {
    session, answers, currentQuestionIndex,
    setSession, setAnswer, goToQuestion, nextQuestion, prevQuestion,
    getAnsweredCount, isAnswered, setSubmitting, isSubmitting, reset,
  } = useTestStore()

  // Sessiya yuklash
  const { data, isLoading } = useQuery({
    queryKey: ['session', id],
    queryFn: () => testService.getSession(id),
    enabled: !session || session.id !== id,
  })

  useEffect(() => {
    if (data) setSession(data)
  }, [data])

  // Vaqt tugaganda
  const handleTimeUp = useCallback(async () => {
    toast.error('⏰ Vaqt tugadi! Test yakunlanmoqda...')
    await submitTest()
  }, [])

  const { timeRemaining, start, stop } = useTimer(handleTimeUp)

  useEffect(() => {
    if (session) start()
    return () => stop()
  }, [session?.id])

  const submitAnswer = async (questionId: number, optionId: number | null) => {
    setAnswer(questionId, optionId)
    try {
      await testService.submitAnswer(id, questionId, optionId)
    } catch {
      // Silent fail — localStorage'da saqlangan
    }
  }

  const submitTest = async () => {
    if (isSubmitting) return
    setSubmitting(true)
    stop()
    try {
      // Barcha javoblarni yuborish
      const q = session?.questions || []
      for (const question of q) {
        const optionId = answers[question.id] ?? null
        if (optionId !== undefined) {
          await testService.submitAnswer(id, question.id, optionId).catch(() => {})
        }
      }
      await testService.finishTest(id)
      reset()
      navigate(`/results/${id}`)
    } catch {
      toast.error('Xatolik yuz berdi')
      setSubmitting(false)
    }
  }

  if (isLoading || !session) return <PageLoader />

  const questions = session.questions
  const currentQ  = questions[currentQuestionIndex]
  const answered  = getAnsweredCount()
  const total     = questions.length
  const timeColor = timeRemaining < 300 ? 'text-red-500' : timeRemaining < 600 ? 'text-yellow-500' : 'text-gray-700'

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      {/* ── Top bar ────────────────────────────────────────────────────────── */}
      <div className="bg-white border-b border-gray-100 sticky top-0 z-10">
        <div className="max-w-4xl mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-primary-600 rounded-lg flex items-center justify-center">
              <span className="text-white text-xs font-black">D</span>
            </div>
            <div className="hidden sm:block">
              <p className="text-xs text-gray-400">DTM Platform</p>
              <p className="text-sm font-semibold text-gray-900">
                {answered}/{total} javob berildi
              </p>
            </div>
          </div>

          {/* Timer */}
          <div className={cn('flex items-center gap-2 px-4 py-2 rounded-xl font-mono font-bold text-lg', {
            'bg-red-50 text-red-500': timeRemaining < 300,
            'bg-yellow-50 text-yellow-600': timeRemaining >= 300 && timeRemaining < 600,
            'bg-gray-50 text-gray-700': timeRemaining >= 600,
          })}>
            <Clock size={18} />
            {formatTime(timeRemaining)}
          </div>

          <Button
            variant="danger"
            size="sm"
            onClick={() => setShowConfirm(true)}
            className="gap-1.5"
            disabled={isSubmitting}
          >
            <Flag size={14} /> Yakunlash
          </Button>
        </div>

        {/* Progress */}
        <div className="max-w-4xl mx-auto px-4 pb-2">
          <ProgressBar value={answered} max={total} size="sm" />
        </div>
      </div>

      {/* ── Main content ──────────────────────────────────────────────────── */}
      <div className="flex-1 max-w-4xl mx-auto w-full px-4 py-6 flex gap-6">

        {/* Question panel */}
        <div className="flex-1 space-y-5">
          {/* Question header */}
          <div className="flex items-start justify-between gap-3">
            <div className="flex items-center gap-2">
              <span className="text-xs bg-primary-100 text-primary-700 px-2.5 py-1 rounded-lg font-semibold">
                {currentQ?.subject_name}
              </span>
              {currentQ?.topic_name && (
                <span className="text-xs text-gray-400">{currentQ.topic_name}</span>
              )}
            </div>
            <span className="text-sm text-gray-400 font-medium whitespace-nowrap">
              {currentQuestionIndex + 1} / {total}
            </span>
          </div>

          {/* Question text */}
          <div className="bg-white rounded-2xl border border-gray-100 shadow-card p-5 sm:p-6">
            {currentQ?.image && (
              <img src={currentQ.image} alt="" className="mb-4 rounded-xl max-h-48 object-contain" />
            )}
            <p className="text-gray-900 text-base sm:text-lg leading-relaxed font-medium">
              {currentQ?.text}
            </p>
          </div>

          {/* Options */}
          <div className="space-y-2.5">
            {currentQ?.options.map((opt) => {
              const selected = answers[currentQ.id] === opt.id
              return (
                <button
                  key={opt.id}
                  onClick={() => submitAnswer(currentQ.id, opt.id)}
                  className={cn('option-btn', selected && 'selected')}
                >
                  <div className="flex items-start gap-3">
                    <span className={cn(
                      'w-7 h-7 rounded-lg flex items-center justify-center text-sm font-bold flex-shrink-0 mt-0.5',
                      selected
                        ? 'bg-primary-600 text-white'
                        : 'bg-gray-100 text-gray-600'
                    )}>
                      {opt.label}
                    </span>
                    <span className="text-sm text-gray-800 leading-relaxed">{opt.text}</span>
                  </div>
                </button>
              )
            })}
          </div>

          {/* Navigation */}
          <div className="flex items-center justify-between pt-2">
            <Button
              variant="outline"
              onClick={prevQuestion}
              disabled={currentQuestionIndex === 0}
              className="gap-2"
            >
              <ChevronLeft size={16} /> Oldingi
            </Button>
            <button
              onClick={() => submitAnswer(currentQ.id, null)}
              className="text-sm text-gray-400 hover:text-gray-600 underline underline-offset-2"
            >
              O'tkazib yuborish
            </button>
            <Button
              variant={currentQuestionIndex === total - 1 ? 'primary' : 'outline'}
              onClick={currentQuestionIndex === total - 1 ? () => setShowConfirm(true) : nextQuestion}
              className="gap-2"
            >
              {currentQuestionIndex === total - 1 ? (
                <><Flag size={16} /> Yakunlash</>
              ) : (
                <>Keyingisi <ChevronRight size={16} /></>
              )}
            </Button>
          </div>
        </div>

        {/* Question grid — faqat katta ekranda */}
        <div className="hidden lg:block w-56 flex-shrink-0">
          <div className="bg-white rounded-2xl border border-gray-100 shadow-card p-4 sticky top-24">
            <p className="text-xs font-semibold text-gray-500 mb-3 uppercase tracking-wide">
              Savollar
            </p>
            <div className="grid grid-cols-5 gap-1.5">
              {questions.map((q, i) => (
                <button
                  key={q.id}
                  onClick={() => goToQuestion(i)}
                  className={cn(
                    'w-8 h-8 rounded-lg text-xs font-medium transition-colors',
                    currentQuestionIndex === i
                      ? 'bg-primary-600 text-white'
                      : isAnswered(q.id)
                      ? 'bg-green-100 text-green-700'
                      : 'bg-gray-100 text-gray-500 hover:bg-gray-200'
                  )}
                >
                  {i + 1}
                </button>
              ))}
            </div>
            <div className="mt-3 pt-3 border-t border-gray-100 space-y-1">
              <div className="flex items-center gap-2 text-xs text-gray-400">
                <span className="w-4 h-4 rounded bg-green-100 inline-block" /> Javob berildi ({answered})
              </div>
              <div className="flex items-center gap-2 text-xs text-gray-400">
                <span className="w-4 h-4 rounded bg-gray-100 inline-block" /> O'tkazildi ({total - answered})
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* ── Confirm modal ─────────────────────────────────────────────────── */}
      {showConfirm && (
        <div className="fixed inset-0 bg-black/40 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-3xl shadow-card-lg p-6 max-w-sm w-full animate-slide-up">
            <div className="text-4xl text-center mb-3">🏁</div>
            <h2 className="text-xl font-bold text-gray-900 text-center mb-2">Testni yakunlaysizmi?</h2>
            <div className="bg-gray-50 rounded-xl p-4 mb-4 space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-500">Javob berildi:</span>
                <span className="font-semibold text-green-600">{answered} ta</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-500">O'tkazildi:</span>
                <span className="font-semibold text-gray-400">{total - answered} ta</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-500">Qolgan vaqt:</span>
                <span className={cn('font-semibold font-mono', timeColor)}>{formatTime(timeRemaining)}</span>
              </div>
            </div>
            <div className="flex gap-3">
              <Button variant="outline" fullWidth onClick={() => setShowConfirm(false)}>
                Davom etish
              </Button>
              <Button fullWidth loading={isSubmitting} onClick={submitTest}>
                Yakunlash ✓
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
