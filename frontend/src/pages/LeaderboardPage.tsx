import { useQuery } from '@tanstack/react-query'
import { resultService } from '@/services/result.service'
import { useAuth } from '@/hooks/useAuth'
import { Card, CardHeader, CardTitle } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { PageLoader } from '@/components/ui/Spinner'
import { Trophy, Medal, Crown } from 'lucide-react'
import { cn } from '@/utils/cn'
import { REGIONS } from '@/utils/format'

const RANK_ICONS = ['🥇', '🥈', '🥉']

export default function LeaderboardPage() {
  const { user } = useAuth()
  const { data: leaders, isLoading } = useQuery({
    queryKey: ['leaderboard'],
    queryFn:  resultService.getLeaderboard,
  })

  if (isLoading) return <PageLoader />

  const top3  = leaders?.slice(0, 3) || []
  const rest  = leaders?.slice(3)    || []

  return (
    <div className="space-y-6 animate-fade-in max-w-2xl mx-auto">
      <div className="text-center">
        <div className="inline-flex items-center justify-center w-14 h-14 bg-yellow-50 rounded-2xl mb-3">
          <Trophy size={28} className="text-yellow-500" />
        </div>
        <h1 className="text-2xl font-bold text-gray-900">Reyting</h1>
        <p className="text-gray-400 text-sm mt-1">Eng yuqori ball olgan o'quvchilar</p>
      </div>

      {/* Top 3 podium */}
      {top3.length >= 3 && (
        <div className="flex items-end justify-center gap-3 py-4">
          {/* 2nd place */}
          <div className="flex flex-col items-center gap-2">
            <Avatar user={top3[1]} size="md" />
            <div className="bg-gray-100 rounded-t-xl w-20 h-20 flex flex-col items-center justify-center">
              <span className="text-2xl">🥈</span>
              <span className="text-xs font-bold text-gray-600 mt-1">{top3[1]?.best_score}</span>
            </div>
          </div>
          {/* 1st place */}
          <div className="flex flex-col items-center gap-2">
            <Crown size={20} className="text-yellow-500" />
            <Avatar user={top3[0]} size="lg" />
            <div className="bg-yellow-400 rounded-t-xl w-24 h-28 flex flex-col items-center justify-center">
              <span className="text-3xl">🥇</span>
              <span className="text-sm font-extrabold text-white mt-1">{top3[0]?.best_score}</span>
            </div>
          </div>
          {/* 3rd place */}
          <div className="flex flex-col items-center gap-2">
            <Avatar user={top3[2]} size="md" />
            <div className="bg-orange-100 rounded-t-xl w-20 h-14 flex flex-col items-center justify-center">
              <span className="text-2xl">🥉</span>
              <span className="text-xs font-bold text-orange-700 mt-1">{top3[2]?.best_score}</span>
            </div>
          </div>
        </div>
      )}

      {/* Full list */}
      <Card padding="none">
        {leaders?.map((leader, idx) => {
          const isMe = user?.id === leader.id
          return (
            <div
              key={leader.id}
              className={cn(
                'flex items-center gap-3 px-4 py-3 border-b border-gray-50 last:border-0 transition-colors',
                isMe && 'bg-primary-50'
              )}
            >
              {/* Rank */}
              <div className="w-8 text-center">
                {idx < 3 ? (
                  <span className="text-xl">{RANK_ICONS[idx]}</span>
                ) : (
                  <span className="text-sm font-bold text-gray-400">#{idx + 1}</span>
                )}
              </div>

              {/* Avatar */}
              <div className={cn(
                'w-9 h-9 rounded-full flex items-center justify-center text-sm font-bold flex-shrink-0',
                isMe ? 'bg-primary-600 text-white' : 'bg-gray-100 text-gray-600'
              )}>
                {leader.avatar ? (
                  <img src={leader.avatar} alt="" className="w-9 h-9 rounded-full object-cover" />
                ) : (
                  <span>{leader.full_name.slice(0, 2).toUpperCase()}</span>
                )}
              </div>

              {/* Info */}
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2">
                  <p className={cn('text-sm font-semibold truncate', isMe && 'text-primary-700')}>
                    {leader.full_name}
                  </p>
                  {isMe && <Badge variant="primary" className="text-xs">Siz</Badge>}
                </div>
                <p className="text-xs text-gray-400">
                  {leader.region ? REGIONS[leader.region] || leader.region : '—'}
                </p>
              </div>

              {/* Score */}
              <div className="text-right">
                <p className={cn(
                  'font-bold text-base',
                  idx === 0 ? 'text-yellow-500' : idx === 1 ? 'text-gray-400' : idx === 2 ? 'text-orange-500' : 'text-gray-700'
                )}>
                  {leader.best_score}
                </p>
                <p className="text-xs text-gray-400">ball</p>
              </div>
            </div>
          )
        })}

        {(!leaders || leaders.length === 0) && (
          <div className="text-center py-16 text-gray-400">
            <Trophy size={40} className="mx-auto mb-3 opacity-20" />
            <p>Hali birorta natija yo'q</p>
          </div>
        )}
      </Card>
    </div>
  )
}

function Avatar({ user, size }: { user: any; size: 'sm' | 'md' | 'lg' }) {
  const s = size === 'lg' ? 'w-14 h-14 text-lg' : size === 'md' ? 'w-11 h-11 text-sm' : 'w-9 h-9 text-xs'
  return (
    <div className={cn('rounded-full bg-primary-100 flex items-center justify-center font-bold text-primary-700', s)}>
      {user?.avatar ? (
        <img src={user.avatar} alt="" className="w-full h-full rounded-full object-cover" />
      ) : (
        user?.full_name?.slice(0, 2).toUpperCase()
      )}
    </div>
  )
}
