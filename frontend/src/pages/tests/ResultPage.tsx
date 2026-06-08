import { useParams, useNavigate, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { testService } from '@/services/test.service'
import { Card, CardHeader, CardTitle } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { ProgressBar } from '@/components/ui/ProgressBar'
import { PageLoader } from '@/components/ui/Spinner'
import { formatTime, getPercentColor, GRADE_COLORS } from '@/utils/format'
import { cn } from '@/utils/cn'
import { CheckCircle, XCircle, MinusCircle, Trophy, RotateCcw, BarChart2, Home } from 'lucide-react'
import { useState } from 'react'
import type { AnswerResult } from '@/types'

export default function ResultPage() {
  const { sessionId } = useParams<{ sessionId: string }>()
  const navigate = useNavigate()
  const id = Number(sessionId)
  const [filter, setFilter] = useState<'all' | 'correct' | 'incorrect' | 'skipped'>('all')
  const [showExplanation, setShowExplanation] = useState<number | null>(null)

  const { data: session, isLoading } = useQuery({
    queryKey: ['result', id],
    queryFn:  () => testService.getResult(id),
  })

  if (isLoading) return <PageLoader />
  if (!session)  return <div className="text-center py-20 text-gray-400">Natija topilmadi</div>

  const pct      = session.percentage
  const grade    = pct >= 85 ? 'A' : pct >= 70 ? 'B' : pct >= 55 ? 'C' : pct >= 40 ? 'D' : 'F'
  const passed   = session.total_score >= 126

  const filteredAnswers: AnswerResult[] = (session.answers || []).filter((a) => {
    if (filter === 'correct')   return a.is_correct
    if (filter === 'incorrect') return !a.is_correct && a.selected_option !== null
    if (filter === 'skipped')   return a.selected_option === null
    return true
  })

  return (
    <div className="space-y-6 animate-fade-in max-w-3xl mx-auto">

      {/* ── Score card ───────────────────────────────────────────────────── */}
      <div className={cn(
        'rounded-3xl p-6 sm:p-8 text-center text-white',
        passed
          ? 'bg-gradient-to-br from-green-500 to-emerald-600'
          : 'bg-gradient-to-br from-primary-500 to-primary-700'
      )}>
        <div className="text-6xl mb-2">{passed ? '🏆' : '📊'}</div>
        <div className="text-5xl font-extrabold mb-1">{session.total_score}</div>
        <div className="text-sm opacity-80 mb-3">/ {session.max_possible_score} ball</div>

        <div className="flex items-center justify-center gap-3 mb-4">
          <span className={cn('text-2xl font-bold px-4 py-1 rounded-xl bg-white/20', GRADE_COLORS[grade])}>
            {grade}
          </span>
          <Badge variant={passed ? 'success' : 'danger'} className="text-sm px-3 py-1">
            {passed ? "✓ O'tdi" : "✗ O'tmadi"}
          </Badge>
        </div>

        <div className="grid grid-cols-3 gap-3 max-w-xs mx-auto">
          <div className="bg-white/10 rounded-xl p-3">
            <div className="text-xl font-bold">{session.correct_count}</div>
            <div className="text-xs opacity-70">To'g'ri</div>
          </div>
          <div className="bg-white/10 rounded-xl p-3">
            <div className="text-xl font-bold">{session.incorrect_count}</div>
            <div className="text-xs opacity-70">Noto'g'ri</div>
          </div>
          <div className="bg-white/10 rounded-xl p-3">
            <div className="text-xl font-bold">{session.skipped_count}</div>
            <div className="text-xs opacity-70">O'tkazildi</div>
          </div>
        </div>
      </div>

      {/* ── Actions ──────────────────────────────────────────────────────── */}
      <div className="flex flex-wrap gap-3">
        <Button variant="outline" className="gap-2" onClick={() => navigate('/tests')}>
          <RotateCcw size={15} /> Qayta topshirish
        </Button>
        <Link to="/dashboard">
          <Button variant="secondary" className="gap-2">
            <BarChart2 size={15} /> Dashboard
          </Button>
        </Link>
        <Link to="/">
          <Button variant="ghost" className="gap-2">
            <Home size={15} /> Bosh sahifa
          </Button>
        </Link>
      </div>

      {/* ── Time info ────────────────────────────────────────────────────── */}
      <Card>
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 text-center">
          <div>
            <p className="text-2xl font-bold text-gray-900">{Math.round(pct)}%</p>
            <p className="text-xs text-gray-400 mt-0.5">Foiz</p>
          </div>
          <div>
            <p className="text-2xl font-bold text-gray-900">{formatTime(session.time_spent_seconds)}</p>
            <p className="text-xs text-gray-400 mt-0.5">Sarflangan vaqt</p>
          </div>
          <div>
            <p className="text-2xl font-bold text-gray-900">
              {session.total_questions > 0
                ? Math.round((session.correct_count / session.total_questions) * 100)
                : 0}%
            </p>
            <p className="text-xs text-gray-400 mt-0.5">Aniqlik</p>
          </div>
          <div>
            <p className="text-2xl font-bold text-gray-900">{session.mode_display}</p>
            <p className="text-xs text-gray-400 mt-0.5">Rejim</p>
          </div>
        </div>
      </Card>

      {/* ── Answers review ───────────────────────────────────────────────── */}
      <Card>
        <CardHeader>
          <CardTitle>Javoblarni ko'rib chiqish</CardTitle>
          <div className="flex gap-1.5 flex-wrap">
            {(['all', 'correct', 'incorrect', 'skipped'] as const).map((f) => (
              <button
                key={f}
                onClick={() => setFilter(f)}
                className={cn(
                  'px-2.5 py-1 rounded-lg text-xs font-medium transition-colors',
                  filter === f
                    ? 'bg-primary-600 text-white'
                    : 'bg-gray-100 text-gray-500 hover:bg-gray-200'
                )}
              >
                {f === 'all' ? 'Hammasi' : f === 'correct' ? `✓ To'g'ri` : f === 'incorrect' ? '✗ Xato' : '— O\'tkazildi'}
              </button>
            ))}
          </div>
        </CardHeader>

        <div className="space-y-3">
          {filteredAnswers.map((answer, idx) => (
            <div
              key={answer.id}
              className={cn(
                'rounded-xl border p-4',
                answer.is_correct
                  ? 'border-green-200 bg-green-50'
                  : answer.selected_option === null
                  ? 'border-gray-200 bg-gray-50'
                  : 'border-red-200 bg-red-50'
              )}
            >
              {/* Question */}
              <div className="flex items-start gap-3 mb-3">
                <span className="w-6 h-6 rounded-full bg-white border flex items-center justify-center text-xs font-bold flex-shrink-0 mt-0.5">
                  {answer.order}
                </span>
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="text-xs text-gray-400">{answer.question.subject_name}</span>
                    {answer.is_correct ? (
                      <CheckCircle size={14} className="text-green-500" />
                    ) : answer.selected_option === null ? (
                      <MinusCircle size={14} className="text-gray-400" />
                    ) : (
                      <XCircle size={14} className="text-red-400" />
                    )}
                  </div>
                  <p className="text-sm text-gray-900 leading-relaxed">{answer.question.text}</p>
                </div>
              </div>

              {/* Answers */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 ml-9">
                {answer.question.options.map((opt) => {
                  const isSelected = answer.selected_option?.id === opt.id
                  const isCorrect  = opt.is_correct
                  return (
                    <div
                      key={opt.id}
                      className={cn(
                        'flex items-start gap-2 px-3 py-2 rounded-lg text-sm',
                        isCorrect && 'bg-green-100 text-green-800 font-medium',
                        isSelected && !isCorrect && 'bg-red-100 text-red-700',
                        !isSelected && !isCorrect && 'text-gray-500'
                      )}
                    >
                      <span className="font-bold flex-shrink-0">{opt.label}.</span>
                      <span>{opt.text}</span>
                    </div>
                  )
                })}
              </div>

              {/* Explanation */}
              {answer.question.explanation && (
                <button
                  onClick={() => setShowExplanation(showExplanation === answer.id ? null : answer.id)}
                  className="ml-9 mt-2 text-xs text-primary-600 hover:underline"
                >
                  {showExplanation === answer.id ? '▲ Yashirish' : '▼ Tushuntirish ko\'rish'}
                </button>
              )}
              {showExplanation === answer.id && (
                <div className="ml-9 mt-2 p-3 bg-white border border-primary-100 rounded-xl text-sm text-gray-700">
                  💡 {answer.question.explanation}
                </div>
              )}
            </div>
          ))}

          {filteredAnswers.length === 0 && (
            <div className="text-center py-8 text-gray-400 text-sm">
              Bu turkumda javob yo'q
            </div>
          )}
        </div>
      </Card>
    </div>
  )
}
