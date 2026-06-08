import api from './api'
import type { LoginResponse, User } from '@/types'

export const authService = {
  async login(email: string, password: string): Promise<LoginResponse> {
    const { data } = await api.post('/auth/login/', { email, password })
    localStorage.setItem('access_token', data.access)
    localStorage.setItem('refresh_token', data.refresh)
    return data
  },

  async register(payload: {
    email: string
    username: string
    first_name: string
    last_name: string
    password: string
    password2: string
    region?: string
  }): Promise<LoginResponse> {
    const { data } = await api.post('/auth/register/', payload)
    localStorage.setItem('access_token', data.tokens.access)
    localStorage.setItem('refresh_token', data.tokens.refresh)
    return { ...data.tokens, user: data.user }
  },

  async logout(refreshToken: string): Promise<void> {
    try {
      await api.post('/auth/logout/', { refresh: refreshToken })
    } finally {
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
    }
  },

  async getProfile(): Promise<User> {
    const { data } = await api.get('/auth/profile/')
    return data
  },

  async updateProfile(payload: Partial<User>): Promise<User> {
    const { data } = await api.patch('/auth/profile/', payload)
    return data
  },

  async changePassword(oldPassword: string, newPassword: string, newPassword2: string) {
    const { data } = await api.post('/auth/profile/password/', {
      old_password: oldPassword,
      new_password: newPassword,
      new_password2: newPassword2,
    })
    return data
  },

  isAuthenticated(): boolean {
    return !!localStorage.getItem('access_token')
  },
}
