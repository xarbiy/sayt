import api from './api'
import type { ProgressData, TestResult, WeakTopic, DailyActivity, LeaderboardUser, DashboardData } from '@/types'

export const resultService = {
  async getProgress(): Promise<ProgressData> {
    const { data } = await api.get('/results/progress/')
    return data
  },

  async getResults(): Promise<TestResult[]> {
    const { data } = await api.get('/results/')
    return data.results ?? data
  },

  async getWeakTopics(): Promise<WeakTopic[]> {
    const { data } = await api.get('/results/weak-topics/')
    return data.results ?? data
  },

  async getDailyActivity(days = 30): Promise<DailyActivity[]> {
    const { data } = await api.get(`/results/daily/?days=${days}`)
    return data.results ?? data
  },

  async getDashboard(): Promise<DashboardData> {
    const { data } = await api.get('/auth/dashboard/')
    return data
  },

  async getLeaderboard(): Promise<LeaderboardUser[]> {
    const { data } = await api.get('/auth/leaderboard/')
    return data.results ?? data
  },
}
