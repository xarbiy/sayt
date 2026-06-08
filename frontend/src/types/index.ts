// ─── Auth ─────────────────────────────────────────────────────────────────────

export interface User {
  id: number
  email: string
  username: string
  first_name: string
  last_name: string
  full_name: string
  avatar: string | null
  region: string | null
  school: string | null
  birth_year: number | null
  phone: string | null
  target_university: string | null
  target_direction: string | null
  is_premium: boolean
  date_joined: string
  last_active: string | null
  total_tests: number
  average_score: number
  best_score: number
  stats: UserStats | null
}

export interface UserStats {
  total_questions: number
  correct_answers: number
  accuracy_percent: number
  current_streak: number
  longest_streak: number
  total_time_spent: number
  rank: number | null
}

export interface AuthTokens {
  access: string
  refresh: string
}

export interface LoginResponse {
  access: string
  refresh: string
  user: User
}

// ─── Subjects ─────────────────────────────────────────────────────────────────

export type SubjectType = 'mandatory' | 'main'
export type Difficulty = 'easy' | 'medium' | 'hard'

export interface Subject {
  id: number
  name_uz: string
  code: string
  subject_type: SubjectType
  icon: string
  color: string
  total_questions: number
  is_active: boolean
}

export interface Topic {
  id: number
  name: string
  description: string
  order: number
}

export interface Option {
  id: number
  label: 'A' | 'B' | 'C' | 'D'
  text: string
  image: string | null
  is_correct?: boolean  // faqat natijada
}

export interface Question {
  id: number
  text: string
  image: string | null
  difficulty: Difficulty
  subject: number
  subject_name: string
  topic: number | null
  topic_name: string | null
  options: Option[]
  explanation?: string
  correct_rate?: number
}

// ─── Tests ────────────────────────────────────────────────────────────────────

export type TestMode = 'real_exam' | 'practice' | 'retry' | 'subject'
export type TestStatus = 'in_progress' | 'completed' | 'abandoned' | 'timed_out'

export interface TestSession {
  id: number
  mode: TestMode
  status: TestStatus
  started_at: string
  duration_minutes: number
  time_remaining: number
  total_questions: number
  subjects: Subject[]
  questions: Question[]
  is_real_exam_mode: boolean
}

export interface TestSessionList {
  id: number
  mode: TestMode
  mode_display: string
  status: TestStatus
  status_display: string
  started_at: string
  finished_at: string | null
  total_questions: number
  correct_count: number
  total_score: number
  percentage: number
  time_spent_seconds: number
}

export interface AnswerResult {
  id: number
  question: Question
  selected_option: { id: number; label: string; text: string } | null
  correct_option: { id: number; label: string; text: string } | null
  is_correct: boolean
  time_spent_seconds: number
  order: number
}

export interface TestSessionResult {
  id: number
  mode: TestMode
  mode_display: string
  status: TestStatus
  started_at: string
  finished_at: string
  duration_minutes: number
  time_spent_seconds: number
  total_questions: number
  correct_count: number
  incorrect_count: number
  skipped_count: number
  total_score: number
  max_possible_score: number
  percentage: number
  answers: AnswerResult[]
}

// ─── Results ──────────────────────────────────────────────────────────────────

export interface SubjectResult {
  subject: Subject
  total_questions: number
  correct_count: number
  incorrect_count: number
  skipped_count: number
  score: number
  percentage: number
}

export interface TestResult {
  id: number
  total_score: number
  max_possible_score: number
  percentage: number
  passed: boolean
  grade: 'A' | 'B' | 'C' | 'D' | 'F'
  time_spent_seconds: number
  time_formatted: string
  created_at: string
  subject_results: SubjectResult[]
}

export interface WeakTopic {
  id: number
  topic: Topic
  subject: Subject
  total_attempts: number
  correct_count: number
  accuracy: number
  last_attempted: string
}

export interface DailyActivity {
  date: string
  tests_count: number
  questions_count: number
  correct_count: number
  study_minutes: number
  best_score: number
}

export interface ProgressData {
  total_tests: number
  total_questions: number
  correct_answers: number
  accuracy: number
  average_score: number
  best_score: number
  current_streak: number
  longest_streak: number
  rank: number | null
  last_7_days: DailyActivity[]
  weak_topics: WeakTopic[]
}

// ─── Leaderboard ──────────────────────────────────────────────────────────────

export interface LeaderboardUser {
  id: number
  username: string
  full_name: string
  avatar: string | null
  region: string | null
  best_score: number
  rank: number | null
}

// ─── Dashboard ────────────────────────────────────────────────────────────────

export interface DashboardData {
  overview: {
    total_tests: number
    average_score: number
    best_score: number
    rank: number | null
  }
  recent_sessions: TestSessionList[]
  weak_topics: WeakTopic[]
}

// ─── API ──────────────────────────────────────────────────────────────────────

export interface PaginatedResponse<T> {
  count: number
  next: string | null
  previous: string | null
  results: T[]
}

export interface ApiError {
  message: string
  errors?: Record<string, string[]>
}

// ─── UI State ─────────────────────────────────────────────────────────────────

export interface UserAnswer {
  questionId: number
  selectedOptionId: number | null
}
