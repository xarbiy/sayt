import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { BarChart2, BookOpen, Clock, Target, TrendingUp, AlertTriangle, ArrowRight, Flame } from 'lucide-react'
import { resultService } from '@/services/result.service'
import { useAuth } from '@/hooks/useAuth'
import { Card, CardHeader, CardTitle } from '@/components/ui/Card'
import { StatCard } from '@/components/ui/StatCard'
import { Badge } from '@/components/ui/Badge'
import { ProgressBar } from '@/components/ui/ProgressBar'
import { Button } from '@/components/ui/Button'
import { PageLoader } from '@/components/ui/Spinner'
import { formatTime, timeAgo, MODE_LABELS, getPercentColor } from '@/utils/format'
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer
} from 'recharts'

export default function DashboardPage() {
  const { user } = useAuth()

  const { data: dashboard, isLoading: dashLoad } = useQuery({
    queryKey: ['dashboard'],
    queryFn:  resultService.getDashboard,
  })

  const { data: progress, isLoading: progressLoad } = useQuery({
    queryKey: ['progress'],
    queryFn:  resultService.getProgress,
  })

  if (dashLoad || progressLoad) return <PageLoader />

  const overview = dashboard?.overview
  const chartData = (progress?.last_7_days || []).map((d) => ({
    name: new Date(d.date).toLocaleDateString('uz-UZ', { weekday: 'short' }),
    ball: d.best_score,
    test: d.tests_count,
  }))

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            Xush kelibsiz, {user?.first_name}! 👋
          </h1>
          <p className="text-gray-400 text-sm mt-0.5">
            Bugungi maqsad: har kuni bir test!
          </p>
        </div>
        <Link to="/tests">
          <Button className="gap-2">
            <BookOpen size={16} /> Test boshlash
          </Button>
        </Link>
      </div>

      {/* Streak banner */}
      {(progress?.current_streak ?? 0) > 0 && (
        <div className="bg-gradient-to-r from-orange-500 to-red-500 rounded-2xl p-4 flex items-center gap-3 text-white">
          <Flame size={28} className="flex-shrink-0" />
          <div>
            <p className="font-bold text-lg">{progress?.current_streak} kunlik seriya! 🔥</p>
            <p className="text-orange-100 text-sm">Davom eting — rekord {progress?.longest_streak} kun</p>
          </div>
        </div>
      )}

      {/* Stats grid */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          label="Jami testlar"
          value={overview?.total_tests ?? 0}
          icon={<BookOpen size={20} />}
          color="#3b82f6"
        />
        <StatCard
          label="O'rtacha ball"
          value={`${overview?.average_score ?? 0}`}
          icon={<BarChart2 size={20} />}
          color="#10b981"
        />
        <StatCard
          label="Eng yuqori ball"
          value={`${overview?.best_score ?? 0}`}
          icon={<Target size={20} />}
          color="#f59e0b"
        />
        <StatCard
          label="Reyting"
          value={overview?.rank ? `#${overview.rank}` : '—'}
          icon={<TrendingUp size={20} />}
          color="#8b5cf6"
        />
      </div>

      {/* Chart + Weak topics */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* 7 kunlik grafik */}
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>7 kunlik natijalar</CardTitle>
            <Badge variant="primary">Ball</Badge>
          </CardHeader>
          {chartData.length > 0 ? (
            <ResponsiveContainer width="100%" height={200}>
              <BarChart data={chartData} margin={{ top: 5, right: 5, bottom: 5, left: -20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f3f4f6" />
                <XAxis dataKey="name" tick={{ fontSize: 12, fill: '#9ca3af' }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 12, fill: '#9ca3af' }} axisLine={false} tickLine={false} />
                <Tooltip
                  contentStyle={{ borderRadius: 12, border: 'none', boxShadow: '0 4px 20px rgba(0,0,0,.1)', fontSize: 13 }}
                  formatter={(v: any) => [`${v} ball`, 'Natija']}
                />
                <Bar dataKey="ball" fill="#3b82f6" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-48 flex flex-col items-center justify-center text-gray-300">
              <BarChart2 size={40} className="mb-2" />
              <p className="text-sm">Hali test topshirilmagan</p>
            </div>
          )}
        </Card>

        {/* Zaif mavzular */}
        <Card>
          <CardHeader>
            <CardTitle>Zaif mavzular</CardTitle>
            <AlertTriangle size={16} className="text-yellow-500" />
          </CardHeader>
          {(progress?.weak_topics?.length ?? 0) > 0 ? (
            <div className="space-y-3">
              {progress!.weak_topics.slice(0, 5).map((wt) => (
                <div key={wt.id}>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-xs text-gray-600 truncate max-w-[70%]">{wt.topic.name}</span>
                    <span className="text-xs font-medium" style={{ color: getPercentColor(wt.accuracy) }}>
                      {wt.accuracy}%
                    </span>
                  </div>
                  <ProgressBar value={wt.accuracy} size="sm" />
                </div>
              ))}
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center h-32 text-gray-300">
              <p className="text-sm">Zaif mavzular yo'q 🎉</p>
            </div>
          )}
        </Card>
      </div>

      {/* So'nggi testlar */}
      <Card>
        <CardHeader>
          <CardTitle>So'nggi testlar</CardTitle>
          <Link to="/tests" className="text-sm text-primary-600 hover:underline flex items-center gap-1">
            Hammasi <ArrowRight size={14} />
          </Link>
        </CardHeader>
        {(dashboard?.recent_sessions?.length ?? 0) > 0 ? (
          <div className="space-y-2">
            {dashboard!.recent_sessions.map((s) => (
              <Link
                key={s.id}
                to={`/results/${s.id}`}
                className="flex items-center justify-between p-3 rounded-xl hover:bg-gray-50 transition-colors border border-transparent hover:border-gray-100 group"
              >
                <div className="flex items-center gap-3">
                  <div className="w-9 h-9 rounded-xl bg-primary-50 flex items-center justify-center text-base">
                    {s.mode === 'real_exam' ? '🏆' : s.mode === 'retry' ? '🔄' : '📝'}
                  </div>
                  <div>
                    <p className="text-sm font-medium text-gray-900">{s.mode_display}</p>
                    <p className="text-xs text-gray-400">{timeAgo(s.started_at)} • {formatTime(s.time_spent_seconds)}</p>
                  </div>
                </div>
                <div className="text-right">
                  <p className="font-bold text-gray-900" style={{ color: getPercentColor(s.percentage) }}>
                    {s.total_score} ball
                  </p>
                  <p className="text-xs text-gray-400">{s.correct_count}/{s.total_questions} to'g'ri</p>
                </div>
              </Link>
            ))}
          </div>
        ) : (
          <div className="text-center py-10 text-gray-400">
            <BookOpen size={36} className="mx-auto mb-2 opacity-30" />
            <p className="text-sm mb-3">Hali birorta test topshirilmagan</p>
            <Link to="/tests">
              <Button size="sm">Birinchi testni boshlang</Button>
            </Link>
          </div>
        )}
      </Card>
    </div>
  )
}
