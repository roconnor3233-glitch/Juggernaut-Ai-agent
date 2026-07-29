import { useState } from 'react'
import { analyzeMarket } from '../services/api'

const LEAGUES = ['WNBA', 'NWSL']
const TIMEFRAMES = ['1Y', '3Y', '5Y', '10Y']

interface AnalysisResult {
  league: string
  investment_score: number
  recommendation: string
  viewership: { current: number; yoy_growth: number; trend: string }
  attendance: { avg_per_game: number; yoy_growth: number; capacity_utilization: number }
  sponsorship: { total_revenue: number; yoy_growth: number; major_sponsors: string[] }
  media_rights: { current_deal_value: number; expiration: string; projected_next_deal: number }
  sentiment: { score: number; trending_topics: string[] }
}

export default function MarketAnalysis() {
  const [league, setLeague] = useState('WNBA')
  const [timeframe, setTimeframe] = useState('5Y')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<AnalysisResult | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    try {
      const data = await analyzeMarket({ league, timeframe })
      setResult(data)
    } catch (err) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(msg || 'Analysis failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const fmt = (n: number) => n?.toLocaleString() ?? '—'
  const pct = (n: number) => n != null ? `${(n * 100).toFixed(1)}%` : '—'

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white mb-1">Market Analysis</h1>
        <p className="text-gray-500 dark:text-gray-400 text-sm">
          Analyze WNBA and NWSL viewership, attendance, sponsorship, and media rights trends.
        </p>
      </div>

      {/* Form */}
      <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6">
        <form onSubmit={handleSubmit} className="flex flex-wrap gap-4 items-end">
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">League</label>
            <select
              value={league}
              onChange={(e) => setLeague(e.target.value)}
              className="border border-gray-300 rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:text-white"
            >
              {LEAGUES.map((l) => <option key={l} value={l}>{l}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Timeframe</label>
            <select
              value={timeframe}
              onChange={(e) => setTimeframe(e.target.value)}
              className="border border-gray-300 rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:border-gray-600 dark:text-white"
            >
              {TIMEFRAMES.map((t) => <option key={t} value={t}>{t}</option>)}
            </select>
          </div>
          <button
            type="submit"
            disabled={loading}
            aria-label="Run market analysis"
            className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? 'Analyzing…' : 'Run Analysis'}
          </button>
        </form>
        {error && <p className="mt-3 text-red-600 text-sm">{error}</p>}
      </div>

      {/* Results */}
      {result && (
        <div className="space-y-4">
          {/* Score card */}
          <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6 flex items-center justify-between">
            <div>
              <p className="text-sm text-gray-500 dark:text-gray-400">{result.league} Investment Score</p>
              <p className="text-4xl font-bold text-gray-900 dark:text-white">{result.investment_score}<span className="text-lg text-gray-400">/10</span></p>
            </div>
            <span className={`px-4 py-2 rounded-full text-sm font-semibold ${
              result.recommendation === 'Strong Buy' ? 'bg-green-100 text-green-800' :
              result.recommendation === 'Buy' ? 'bg-blue-100 text-blue-800' :
              result.recommendation === 'Hold' ? 'bg-yellow-100 text-yellow-800' :
              'bg-red-100 text-red-800'
            }`}>
              {result.recommendation}
            </span>
          </div>

          {/* Metrics grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6">
              <h3 className="font-semibold text-gray-900 dark:text-white mb-3">📺 Viewership</h3>
              <dl className="space-y-1 text-sm">
                <div className="flex justify-between"><dt className="text-gray-500">Average Viewers</dt><dd className="font-medium">{fmt(result.viewership?.current)}</dd></div>
                <div className="flex justify-between"><dt className="text-gray-500">YoY Growth</dt><dd className="font-medium text-green-600">{pct(result.viewership?.yoy_growth)}</dd></div>
                <div className="flex justify-between"><dt className="text-gray-500">Trend</dt><dd className="font-medium capitalize">{result.viewership?.trend}</dd></div>
              </dl>
            </div>
            <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6">
              <h3 className="font-semibold text-gray-900 dark:text-white mb-3">🏟️ Attendance</h3>
              <dl className="space-y-1 text-sm">
                <div className="flex justify-between"><dt className="text-gray-500">Avg per Game</dt><dd className="font-medium">{fmt(result.attendance?.avg_per_game)}</dd></div>
                <div className="flex justify-between"><dt className="text-gray-500">YoY Growth</dt><dd className="font-medium text-green-600">{pct(result.attendance?.yoy_growth)}</dd></div>
                <div className="flex justify-between"><dt className="text-gray-500">Capacity Utilization</dt><dd className="font-medium">{pct(result.attendance?.capacity_utilization)}</dd></div>
              </dl>
            </div>
            <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6">
              <h3 className="font-semibold text-gray-900 dark:text-white mb-3">💰 Sponsorship</h3>
              <dl className="space-y-1 text-sm">
                <div className="flex justify-between"><dt className="text-gray-500">Total Revenue</dt><dd className="font-medium">${fmt(result.sponsorship?.total_revenue)}M</dd></div>
                <div className="flex justify-between"><dt className="text-gray-500">YoY Growth</dt><dd className="font-medium text-green-600">{pct(result.sponsorship?.yoy_growth)}</dd></div>
                <div className="flex justify-between"><dt className="text-gray-500">Key Sponsors</dt><dd className="font-medium text-right max-w-[180px] truncate">{result.sponsorship?.major_sponsors?.slice(0,3).join(', ')}</dd></div>
              </dl>
            </div>
            <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6">
              <h3 className="font-semibold text-gray-900 dark:text-white mb-3">📡 Media Rights</h3>
              <dl className="space-y-1 text-sm">
                <div className="flex justify-between"><dt className="text-gray-500">Current Deal</dt><dd className="font-medium">${fmt(result.media_rights?.current_deal_value)}M</dd></div>
                <div className="flex justify-between"><dt className="text-gray-500">Expiration</dt><dd className="font-medium">{result.media_rights?.expiration}</dd></div>
                <div className="flex justify-between"><dt className="text-gray-500">Projected Next</dt><dd className="font-medium text-green-600">${fmt(result.media_rights?.projected_next_deal)}M</dd></div>
              </dl>
            </div>
          </div>

          {/* Sentiment */}
          <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6">
            <h3 className="font-semibold text-gray-900 dark:text-white mb-3">📊 Social Sentiment</h3>
            <div className="flex items-center gap-4">
              <div className="text-3xl font-bold text-gray-900 dark:text-white">
                {((result.sentiment?.score ?? 0) * 100).toFixed(0)}<span className="text-base text-gray-400">/100</span>
              </div>
              <div className="flex flex-wrap gap-2">
                {result.sentiment?.trending_topics?.map((topic) => (
                  <span key={topic} className="px-2 py-1 bg-blue-100 text-blue-700 text-xs rounded-full">{topic}</span>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
