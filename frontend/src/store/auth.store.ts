/**
 * Auth Store — Zustand
 * Global autentifikatsiya holati
 */

import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import type { User } from '@/types'
import { authService } from '@/services/auth.service'

interface AuthState {
  user: User | null
  isAuthenticated: boolean
  isLoading: boolean

  login: (email: string, password: string) => Promise<void>
  register: (payload: {
    email: string
    username: string
    first_name: string
    last_name: string
    password: string
    password2: string
    region?: string
  }) => Promise<void>
  logout: () => Promise<void>
  updateUser: (user: User) => void
  fetchProfile: () => Promise<void>
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      isAuthenticated: false,
      isLoading: false,

      login: async (email, password) => {
        set({ isLoading: true })
        try {
          const res = await authService.login(email, password)
          set({ user: res.user, isAuthenticated: true, isLoading: false })
        } catch (error) {
          set({ isLoading: false })
          throw error
        }
      },

      register: async (payload) => {
        set({ isLoading: true })
        try {
          const res = await authService.register(payload)
          set({ user: res.user, isAuthenticated: true, isLoading: false })
        } catch (error) {
          set({ isLoading: false })
          throw error
        }
      },

      logout: async () => {
        const refreshToken = localStorage.getItem('refresh_token') || ''
        try {
          await authService.logout(refreshToken)
        } finally {
          set({ user: null, isAuthenticated: false })
        }
      },

      updateUser: (user) => set({ user }),

      fetchProfile: async () => {
        try {
          const user = await authService.getProfile()
          set({ user, isAuthenticated: true })
        } catch {
          set({ user: null, isAuthenticated: false })
        }
      },
    }),
    {
      name: 'dtm-auth',
      partialize: (state) => ({
        user: state.user,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
)
