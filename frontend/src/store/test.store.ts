/**
 * Test Store — Zustand
 * Faol test sessiyasi holati
 */

import { create } from 'zustand'
import type { TestSession, UserAnswer } from '@/types'

interface TestState {
  session: TestSession | null
  answers: Record<number, number | null>  // questionId -> optionId
  currentQuestionIndex: number
  timeRemaining: number
  isSubmitting: boolean

  setSession: (session: TestSession) => void
  setAnswer: (questionId: number, optionId: number | null) => void
  goToQuestion: (index: number) => void
  nextQuestion: () => void
  prevQuestion: () => void
  setTimeRemaining: (t: number) => void
  setSubmitting: (v: boolean) => void
  reset: () => void

  // Computed
  getAnsweredCount: () => number
  getSkippedCount: () => number
  isAnswered: (questionId: number) => boolean
}

export const useTestStore = create<TestState>((set, get) => ({
  session: null,
  answers: {},
  currentQuestionIndex: 0,
  timeRemaining: 0,
  isSubmitting: false,

  setSession: (session) => {
    // Avvalgi javoblarni tiklash (sahifa yangilansa)
    const saved = localStorage.getItem(`test_answers_${session.id}`)
    const savedAnswers = saved ? JSON.parse(saved) : {}
    set({
      session,
      answers: savedAnswers,
      currentQuestionIndex: 0,
      timeRemaining: session.time_remaining,
    })
  },

  setAnswer: (questionId, optionId) => {
    const { session, answers } = get()
    const newAnswers = { ...answers, [questionId]: optionId }
    set({ answers: newAnswers })
    // LocalStorage'ga saqlash (sahifa yangilansa yo'qolmasin)
    if (session) {
      localStorage.setItem(`test_answers_${session.id}`, JSON.stringify(newAnswers))
    }
  },

  goToQuestion: (index) => set({ currentQuestionIndex: index }),

  nextQuestion: () => {
    const { session, currentQuestionIndex } = get()
    if (session && currentQuestionIndex < session.questions.length - 1) {
      set({ currentQuestionIndex: currentQuestionIndex + 1 })
    }
  },

  prevQuestion: () => {
    const { currentQuestionIndex } = get()
    if (currentQuestionIndex > 0) {
      set({ currentQuestionIndex: currentQuestionIndex - 1 })
    }
  },

  setTimeRemaining: (t) => set({ timeRemaining: t }),
  setSubmitting: (v) => set({ isSubmitting: v }),

  reset: () => {
    const { session } = get()
    if (session) {
      localStorage.removeItem(`test_answers_${session.id}`)
    }
    set({
      session: null,
      answers: {},
      currentQuestionIndex: 0,
      timeRemaining: 0,
      isSubmitting: false,
    })
  },

  getAnsweredCount: () => {
    const { answers } = get()
    return Object.values(answers).filter((v) => v !== null).length
  },

  getSkippedCount: () => {
    const { session, answers } = get()
    if (!session) return 0
    return session.questions.length - Object.values(answers).filter((v) => v !== null).length
  },

  isAnswered: (questionId) => {
    const { answers } = get()
    return answers[questionId] !== undefined && answers[questionId] !== null
  },
}))
