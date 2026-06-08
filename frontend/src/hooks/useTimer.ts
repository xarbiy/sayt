import { useEffect, useRef, useCallback } from 'react'
import { useTestStore } from '@/store/test.store'

/**
 * Test taymeri — countdown
 * @param onTimeUp - vaqt tugaganda chaqiriladi
 */
export function useTimer(onTimeUp?: () => void) {
  const { timeRemaining, setTimeRemaining } = useTestStore()
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null)

  const start = useCallback(() => {
    if (intervalRef.current) return
    intervalRef.current = setInterval(() => {
      setTimeRemaining(useTestStore.getState().timeRemaining - 1)
      if (useTestStore.getState().timeRemaining <= 0) {
        stop()
        onTimeUp?.()
      }
    }, 1000)
  }, [onTimeUp])

  const stop = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current)
      intervalRef.current = null
    }
  }, [])

  useEffect(() => {
    return () => stop()
  }, [stop])

  return { timeRemaining, start, stop }
}
