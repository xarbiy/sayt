import { cn } from '@/utils/cn'

interface ProgressBarProps {
  value: number       // 0-100
  max?: number
  color?: string
  size?: 'sm' | 'md' | 'lg'
  showLabel?: boolean
  className?: string
  animated?: boolean
}

const sizes = { sm: 'h-1.5', md: 'h-2.5', lg: 'h-4' }

export function ProgressBar({
  value, max = 100, color, size = 'md',
  showLabel, className, animated
}: ProgressBarProps) {
  const pct = Math.min(100, Math.max(0, (value / max) * 100))
  const barColor = color || (pct >= 70 ? '#22c55e' : pct >= 40 ? '#f59e0b' : '#ef4444')

  return (
    <div className={cn('flex items-center gap-3', className)}>
      <div className={cn('flex-1 bg-gray-100 rounded-full overflow-hidden', sizes[size])}>
        <div
          className={cn('h-full rounded-full transition-all duration-500', animated && 'animate-pulse-soft')}
          style={{ width: `${pct}%`, backgroundColor: barColor }}
        />
      </div>
      {showLabel && (
        <span className="text-xs font-medium text-gray-500 w-9 text-right">
          {Math.round(pct)}%
        </span>
      )}
    </div>
  )
}
