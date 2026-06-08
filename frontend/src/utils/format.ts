/** Vaqtni formatlash: 125 soniya → "2:05" */
export function formatTime(seconds: number): string {
  const h = Math.floor(seconds / 3600)
  const m = Math.floor((seconds % 3600) / 60)
  const s = seconds % 60
  if (h > 0) return `${h}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
  return `${m}:${String(s).padStart(2, '0')}`
}

/** Ball asosida rang */
export function getScoreColor(score: number, max = 189): string {
  const pct = (score / max) * 100
  if (pct >= 70) return 'text-green-600'
  if (pct >= 40) return 'text-yellow-600'
  return 'text-red-500'
}

/** Foiz asosida rang */
export function getPercentColor(pct: number): string {
  if (pct >= 70) return '#22c55e'
  if (pct >= 40) return '#f59e0b'
  return '#ef4444'
}

/** Baho (A/B/C/D/F) asosida rang */
export const GRADE_COLORS: Record<string, string> = {
  A: 'bg-green-100 text-green-700',
  B: 'bg-blue-100 text-blue-700',
  C: 'bg-yellow-100 text-yellow-700',
  D: 'bg-orange-100 text-orange-700',
  F: 'bg-red-100 text-red-700',
}

/** Viloyat nomini o'zbekcha qaytarish */
export const REGIONS: Record<string, string> = {
  tashkent_city:  'Toshkent shahri',
  tashkent:       'Toshkent viloyati',
  andijan:        'Andijon',
  fergana:        "Farg'ona",
  namangan:       'Namangan',
  samarkand:      'Samarqand',
  bukhara:        'Buxoro',
  kashkadarya:    'Qashqadaryo',
  surkhandarya:   'Surxondaryo',
  syrdarya:       'Sirdaryo',
  jizzakh:        'Jizzax',
  navoi:          'Navoiy',
  khorezm:        'Xorazm',
  karakalpakstan: "Qoraqalpog'iston",
}

/** Sanani o'qilishi oson formatda */
export function formatDate(dateStr: string): string {
  const d = new Date(dateStr)
  return d.toLocaleDateString('uz-UZ', {
    year: 'numeric', month: 'long', day: 'numeric'
  })
}

/** Nisbiy vaqt: "3 soat oldin" */
export function timeAgo(dateStr: string): string {
  const diff = Date.now() - new Date(dateStr).getTime()
  const minutes = Math.floor(diff / 60000)
  if (minutes < 1)    return 'Hozirgina'
  if (minutes < 60)   return `${minutes} daqiqa oldin`
  const hours = Math.floor(minutes / 60)
  if (hours < 24)     return `${hours} soat oldin`
  const days = Math.floor(hours / 24)
  return `${days} kun oldin`
}

/** Test rejimi nomi */
export const MODE_LABELS: Record<string, string> = {
  real_exam: '🏆 Haqiqiy imtihon',
  practice:  '📝 Mashq',
  retry:     '🔄 Xatolarni qayta ishlash',
  subject:   '📚 Fan bo\'yicha',
}
