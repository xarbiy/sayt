import { useAuthStore } from '@/store/auth.store'

/** Auth holatiga qulay kirish */
export function useAuth() {
  const { user, isAuthenticated, isLoading, login, register, logout, fetchProfile, updateUser } =
    useAuthStore()

  return { user, isAuthenticated, isLoading, login, register, logout, fetchProfile, updateUser }
}
