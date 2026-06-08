import api from './api'
import type { TestSession, TestSessionList, TestSessionResult } from '@/types'

export const testService = {
  async startTest(payload: {
    mode: string
    subject_ids?: number[]
    session_id?: number
  }): Promise<TestSession> {
    const { data } = await api.post('/tests/start/', payload)
    return data
  },

  async getSession(sessionId: number): Promise<TestSession> {
    const { data } = await api.get(`/tests/${sessionId}/`)
    return data
  },

  async submitAnswer(sessionId: number, questionId: number, optionId: number | null) {
    const { data } = await api.post(`/tests/${sessionId}/answer/`, {
      question: questionId,
      selected_option: optionId,
    })
    return data
  },

  async finishTest(sessionId: number): Promise<{ result_id: number; session: TestSessionResult }> {
    const { data } = await api.post(`/tests/${sessionId}/finish/`)
    return data
  },

  async getResult(sessionId: number): Promise<TestSessionResult> {
    const { data } = await api.get(`/tests/${sessionId}/result/`)
    return data
  },

  async getHistory(): Promise<TestSessionList[]> {
    const { data } = await api.get('/tests/history/')
    return data
  },
}
