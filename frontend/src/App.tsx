import { Routes, Route, Navigate } from 'react-router-dom'
import { useEffect } from 'react'
import { Layout, TestLayout } from '@/components/layout/Layout'
import { ProtectedRoute } from '@/components/layout/ProtectedRoute'
import { useAuth } from '@/hooks/useAuth'

// Pages (lazy loaded)
import { lazy, Suspense } from 'react'
import { PageLoader } from '@/components/ui/Spinner'

const HomePage       = lazy(() => import('@/pages/HomePage'))
const LoginPage      = lazy(() => import('@/pages/auth/LoginPage'))
const RegisterPage   = lazy(() => import('@/pages/auth/RegisterPage'))
const DashboardPage  = lazy(() => import('@/pages/DashboardPage'))
const TestsPage      = lazy(() => import('@/pages/tests/TestsPage'))
const TestPage       = lazy(() => import('@/pages/tests/TestPage'))
const ResultPage     = lazy(() => import('@/pages/tests/ResultPage'))
const LeaderboardPage = lazy(() => import('@/pages/LeaderboardPage'))
const ProfilePage    = lazy(() => import('@/pages/ProfilePage'))

function App() {
  const { isAuthenticated, fetchProfile } = useAuth()

  useEffect(() => {
    if (isAuthenticated) {
      fetchProfile()
    }
  }, [])

  return (
    <Suspense fallback={<PageLoader />}>
      <Routes>
        {/* Umumiy sahifalar */}
        <Route element={<Layout />}>
          <Route path="/" element={<HomePage />} />
          <Route path="/leaderboard" element={<LeaderboardPage />} />

          {/* Himoyalangan sahifalar */}
          <Route path="/dashboard" element={
            <ProtectedRoute><DashboardPage /></ProtectedRoute>
          } />
          <Route path="/tests" element={
            <ProtectedRoute><TestsPage /></ProtectedRoute>
          } />
          <Route path="/profile" element={
            <ProtectedRoute><ProfilePage /></ProtectedRoute>
          } />
          <Route path="/results/:sessionId" element={
            <ProtectedRoute><ResultPage /></ProtectedRoute>
          } />
        </Route>

        {/* Test sahifasi — alohida layout (navbar yo'q) */}
        <Route element={<TestLayout />}>
          <Route path="/test/:sessionId" element={
            <ProtectedRoute><TestPage /></ProtectedRoute>
          } />
        </Route>

        {/* Auth sahifalar */}
        <Route path="/login" element={
          isAuthenticated ? <Navigate to="/dashboard" replace /> : <LoginPage />
        } />
        <Route path="/register" element={
          isAuthenticated ? <Navigate to="/dashboard" replace /> : <RegisterPage />
        } />

        {/* 404 */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  )
}

export default App
