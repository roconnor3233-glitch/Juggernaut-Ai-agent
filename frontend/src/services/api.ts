import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000, // 60s — AI agent calls can be slow
  headers: {
    'Content-Type': 'application/json',
  },
})

// Attach JWT token to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle 401 globally — redirect to login
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// ── Auth ────────────────────────────────────────────────────────────────────
export const login = async (username: string, password: string) => {
  const form = new URLSearchParams()
  form.append('username', username)
  form.append('password', password)
  const response = await api.post('/auth/login', form, {
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  })
  return response.data
}

export const register = async (data: {
  email: string
  username: string
  password: string
  full_name?: string
}) => {
  const response = await api.post('/auth/register', data)
  return response.data
}

export const getMe = async () => {
  const response = await api.get('/auth/me')
  return response.data
}

// ── Market Analysis ─────────────────────────────────────────────────────────
export const analyzeMarket = async (data: {
  league: string
  timeframe: string
  metrics?: string[]
}) => {
  const response = await api.post('/analysis/market', data)
  return response.data
}

export const getMarketAnalysis = async (id: number) => {
  const response = await api.get(`/analysis/market/${id}`)
  return response.data
}

export const listMarketAnalyses = async (league: string, limit = 10) => {
  const response = await api.get(`/analysis/market/league/${league}`, { params: { limit } })
  return response.data
}

// ── Return Prediction ────────────────────────────────────────────────────────
export const predictReturns = async (data: {
  league: string
  investment_scenario: {
    initial_investment: number
    ownership_stake: number
    investment_date: string
  }
  market_analysis_id?: number
}) => {
  const response = await api.post('/analysis/returns', data)
  return response.data
}

export const getReturnPrediction = async (id: number) => {
  const response = await api.get(`/analysis/returns/${id}`)
  return response.data
}

// ── Investor Discovery ───────────────────────────────────────────────────────
export const discoverInvestors = async (data: {
  criteria: {
    investor_types?: string[]
    min_aum?: number
    sports_focus?: boolean
    womens_sports_experience?: boolean
    min_score?: number
  }
  limit?: number
}) => {
  const response = await api.post('/investors/discover', data)
  return response.data
}

export const getInvestor = async (id: string) => {
  const response = await api.get(`/investors/${id}`)
  return response.data
}

export const listInvestors = async (params?: {
  investor_type?: string
  min_score?: number
  limit?: number
}) => {
  const response = await api.get('/investors', { params })
  return response.data
}

export const markInvestorContacted = async (id: string) => {
  const response = await api.put(`/investors/${id}/contact`)
  return response.data
}

// ── Dashboard ────────────────────────────────────────────────────────────────
export const getDashboardMetrics = async () => {
  const response = await api.get('/dashboard/metrics')
  return response.data
}

export const getMarketTrends = async (params?: { league?: string; days?: number }) => {
  const response = await api.get('/dashboard/market-trends', { params })
  return response.data
}

export const getInvestorStats = async () => {
  const response = await api.get('/dashboard/investor-stats')
  return response.data
}

// ── Reports ──────────────────────────────────────────────────────────────────
export const generateReport = async (data: {
  report_type: string
  title: string
  market_analysis_id?: number
  return_prediction_id?: number
}) => {
  const response = await api.post('/reports/generate', data)
  return response.data
}

export const getReport = async (id: number) => {
  const response = await api.get(`/reports/${id}`)
  return response.data
}

export const listReports = async (params?: { report_type?: string; limit?: number }) => {
  const response = await api.get('/reports', { params })
  return response.data
}

// ── Outreach ─────────────────────────────────────────────────────────────────
export const generateOutreach = async (data: {
  investor_id: string
  material_type: string
  market_analysis_id?: number
  return_prediction_id?: number
  custom_notes?: string
}) => {
  const response = await api.post('/outreach/generate', data)
  return response.data
}

export const getOutreachMaterial = async (id: number) => {
  const response = await api.get(`/outreach/${id}`)
  return response.data
}

export default api
