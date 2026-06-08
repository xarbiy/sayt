import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

/** Tailwind classlarni birlashtirish uchun utility */
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}
