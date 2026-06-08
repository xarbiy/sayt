import { type ReactNode } from 'react'
import { cn } from '@/utils/cn'
import { Card } from './Card'

interface StatCardProps {
  label: string
  value: string | number
  icon?: ReactNode
  color?: string
  trend?: { value: number; label: string }
  className?: string
}

export function StatCard({ label, value, icon, color = '#3b82f6', trend, className }: StatCardProps) {
  return (
    <Card className={cn('', className)}>
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <p className="text-sm text-gray-500 mb-1">{label}</p>
          <p className="text-2xl font-bold text-gray-900">{value}</p>
          {trend && (
            <p className={cn('text-xs mt-1', trend.value >= 0 ? 'text-green-600' : 'text-red-500')}>
              {trend.value >= 0 ? '↑' : '↓'} {Math.abs(trend.value)} {trend.label}
            </p>
          )}
        </div>
        {icon && (
          <div
            className="w-11 h-11 rounded-xl flex items-center justify-center text-xl flex-shrink-0"
            style={{ backgroundColor: `${color}18` }}
          >
            {icon}
          </div>
        )}
      </div>
    </Card>
  )
}
