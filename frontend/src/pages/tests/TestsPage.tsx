import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { subjectService } from '@/services/subject.service'
import { testService } from '@/services/test.service'
import { useTestStore } from '@/store/test.store'
import { Card, CardHeader, CardTitle } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { PageLoader } from '@/components/ui/Spinner'
import { BookOpen, Clock, Zap, RotateCcw, CheckCircle } from 'lucide-react'
import { cn } from '@/utils/cn'
import toast from 'react-hot-toast'
import type { Subject } from '@/types'

type Mode = 'real_exam' | 'practice' | 'subject'

const MODES = [
  {
    id: 'real_exam' as Mode,
    icon: '🏆',
    title: 'Haqiqiy imtihon',
    desc: '3 majburiy + 2 asosiy fan • 90 savol • 3 soat',
    color: '#f59e0b',
    needsMain: true,
  },
  {
    id: 'practice' as Mode,
    icon: '📝',
    title: 'Mashq testi',
    desc: 'Barcha fanlardan • 30 savol • 60 daqiqa',
    color: '#3b82f6',
    needsMain: false,
  },
  {
    id: 'subject' as Mode,
    icon: '📚',
    title: 'Fan bo\'yicha',
    desc: 'O\'zingiz tanlagan fan • 30 savol',
    color: '#10b981',
    needsMain: false,
  },
]

export default function TestsPage() {
  const navigate = useNavigate()
  const { setSession } = useTestStore()
  const [selectedMode, setSelectedMode] = useState<Mode>('practice')
  const [selectedMains, setSelectedMains] = useState<number[]>([])
  const [selectedSubjects, setSelectedSubjects] = useState<number[]>([])
  const [isStarting, setIsStarting] = useState(false)

  const { data: mandatory, isLoading: ml } = useQuery({
    queryKey: ['mandatory-subjects'],
    queryFn: subjectService.getMandatory,
  })
  const { data: main, isLoading: maL } = useQuery({
    queryKey: ['main-subjects'],
    queryFn: subjectService.getMain,
  })

  if (ml || maL) return <PageLoader />

  const toggleMain = (id: number) => {
    setSelectedMains((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : prev.length < 2 ? [...prev, id] : prev
    )
  }

  const toggleSubject = (id: number) => {
    setSelectedSubjects((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    )
  }

  const canStart = () => {
    if (selectedMode === 'real_exam') return selectedMains.length === 2
    if (selectedMode === 'subject')   return selectedSubjects.length > 0
    return true
  }

  const handleStart = async () => {
    setIsStarting(true)
    try {
      let subjectIds: number[] = []
      if (selectedMode === 'real_exam') subjectIds = selectedMains
      if (selectedMode === 'subject')   subjectIds = selectedSubjects

      const session = await testService.startTest({
        mode: selectedMode,
        subject_ids: subjectIds,
      })
      setSession(session)
      toast.success('Test boshlandi! ✅')
      navigate(`/test/${session.id}`)
    } catch {
      toast.error('Test boshlanmadi. Iltimos qaytadan urinib ko\'ring')
    } finally {
      setIsStarting(false)
    }
  }

  return (
    <div className="space-y-6 animate-fade-in max-w-3xl mx-auto">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Test boshlash</h1>
        <p className="text-gray-400 text-sm mt-1">Rejim tanlang va imtihonga kirishing</p>
      </div>

      {/* Rejim tanlash */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
        {MODES.map((m) => (
          <button
            key={m.id}
            onClick={() => setSelectedMode(m.id)}
            className={cn(
              'text-left p-4 rounded-2xl border-2 transition-all',
              selectedMode === m.id
                ? 'border-primary-500 bg-primary-50'
                : 'border-gray-100 bg-white hover:border-gray-200'
            )}
          >
            <div className="text-2xl mb-2">{m.icon}</div>
            <p className="font-semibold text-gray-900 text-sm">{m.title}</p>
            <p className="text-xs text-gray-400 mt-1 leading-relaxed">{m.desc}</p>
            {selectedMode === m.id && (
              <CheckCircle size={16} className="text-primary-500 mt-2" />
            )}
          </button>
        ))}
      </div>

      {/* Haqiqiy imtihon — asosiy fanlar */}
      {selectedMode === 'real_exam' && (
        <Card>
          <CardHeader>
            <CardTitle>2 ta asosiy fan tanlang</CardTitle>
            <Badge variant={selectedMains.length === 2 ? 'success' : 'warning'}>
              {selectedMains.length}/2
            </Badge>
          </CardHeader>
          <div className="mb-3 p-3 bg-gray-50 rounded-xl">
            <p className="text-xs text-gray-500 font-medium mb-2">📌 Majburiy fanlar (avtomatik qo'shiladi):</p>
            <div className="flex gap-2 flex-wrap">
              {mandatory?.map((s) => (
                <span key={s.id} className="inline-flex items-center gap-1.5 text-xs bg-white border border-gray-200 px-2.5 py-1 rounded-lg">
                  <span>{s.icon}</span> {s.name_uz}
                </span>
              ))}
            </div>
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
            {main?.map((s) => (
              <SubjectBtn
                key={s.id}
                subject={s}
                selected={selectedMains.includes(s.id)}
                disabled={!selectedMains.includes(s.id) && selectedMains.length >= 2}
                onClick={() => toggleMain(s.id)}
              />
            ))}
          </div>
        </Card>
      )}

      {/* Fan bo'yicha — fanlar */}
      {selectedMode === 'subject' && (
        <Card>
          <CardHeader>
            <CardTitle>Fan(lar) tanlang</CardTitle>
            <Badge variant="primary">{selectedSubjects.length} ta</Badge>
          </CardHeader>
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
            {[...(mandatory || []), ...(main || [])].map((s) => (
              <SubjectBtn
                key={s.id}
                subject={s}
                selected={selectedSubjects.includes(s.id)}
                onClick={() => toggleSubject(s.id)}
              />
            ))}
          </div>
        </Card>
      )}

      {/* Start button */}
      <div className="bg-white rounded-2xl border border-gray-100 shadow-card p-4 flex flex-col sm:flex-row items-center justify-between gap-4">
        <div>
          {selectedMode === 'real_exam' && (
            <div className="flex items-center gap-4 text-sm text-gray-500">
              <span className="flex items-center gap-1.5"><BookOpen size={14} /> 90 savol</span>
              <span className="flex items-center gap-1.5"><Clock size={14} /> 3 soat</span>
              <span className="flex items-center gap-1.5"><Zap size={14} /> 189 ball</span>
            </div>
          )}
          {selectedMode === 'practice' && (
            <div className="flex items-center gap-4 text-sm text-gray-500">
              <span className="flex items-center gap-1.5"><BookOpen size={14} /> 30 savol</span>
              <span className="flex items-center gap-1.5"><Clock size={14} /> 60 daqiqa</span>
            </div>
          )}
        </div>
        <Button
          onClick={handleStart}
          disabled={!canStart()}
          loading={isStarting}
          size="lg"
          className="w-full sm:w-auto"
        >
          🚀 Testni boshlash
        </Button>
      </div>
    </div>
  )
}

function SubjectBtn({
  subject, selected, disabled, onClick
}: {
  subject: Subject
  selected: boolean
  disabled?: boolean
  onClick: () => void
}) {
  return (
    <button
      onClick={onClick}
      disabled={disabled}
      className={cn(
        'flex items-center gap-2 p-3 rounded-xl border text-left transition-all text-sm',
        selected
          ? 'border-primary-400 bg-primary-50 ring-2 ring-primary-200'
          : 'border-gray-100 bg-white hover:border-gray-200',
        disabled && 'opacity-40 cursor-not-allowed'
      )}
    >
      <span className="text-lg">{subject.icon}</span>
      <div className="flex-1 min-w-0">
        <p className="font-medium text-gray-900 truncate text-xs">{subject.name_uz}</p>
        <p className="text-xs text-gray-400">{subject.total_questions} ta savol</p>
      </div>
      {selected && <CheckCircle size={14} className="text-primary-500 flex-shrink-0" />}
    </button>
  )
}
