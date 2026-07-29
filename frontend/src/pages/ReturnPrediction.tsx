import { useState } from 'react'
import { predictReturns } from '../services/api'

const LEAGUES = ['WNBA', 'NWSL']

interface ReturnResult {
  investment_scenario: { initial_investment: number; ownership_stake: number; investment_date: string }
  returns: { irr: number; roi_5_year: number; moic: number }
  scenarios: {
    best_case: { irr: number; roi: number }
    base_case: { irr: number; roi: number }
    worst_case: { irr: number; roi: number }
  }
  risk_factors: string[]
  revenue_forecast: Record<string, number>
}

export default function ReturnPrediction() {
  const [league, setLeague] = useState('WNBA')
  const [investment, setInvestment] = useState('50000000')
  const [stake, setStake] = useState('0.15')
  const [date, setDate] = useState('2026-Q3')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<ReturnResult | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    try {
      const data = await predictReturns({
        league,
        investment_scenario: {
          initial_investment: parseFloat(investment),
          ownership_stake: parseFloat(stake),
          investment_date: date,
        },
      })
      setResult(data)
    } catch (err) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(msg || 'Prediction failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const fmtM = (n: number) => n != null ? `$${(n / 1_000_000).toFixed(1)}M` : '—'
  const pct = (n: number) => n != null ? `${(n * 100).toFixed(1)}%` : '—'

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white mb-1">Return Prediction</h1>
        <p className="text-gray-500 dark:text-gray-400 text-sm">
          Generate financial forecasts, IRR projections, and scenario analysis for your investment.
        </p>
      </div>

      {/* Form */}
      <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6">
        <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">League</label>
            <select value={league} onChange={(e) => setLeague(e.target.value)}
              className="w-full border border-gray-300 rounded-md px-3 py-2 text-sm dark:bg-gray-700 dark:border-gray-600 dark:text-white">
              {LEAGUES.map((l) => <option key={l} value={l}>{l}</option>)}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Initial Investment ($)</label>
            <input type="number" value={investment} onChange={(e) => setInvestment(e.target.value)} min="1000000"
              className="w-full border border-gray-300 rounded-md px-3 py-2 text-sm dark:bg-gray-700 dark:border-gray-600 dark:text-white" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Ownership Stake (0–1)</label>
            <input type="number" value={stake} onChange={(e) => setStake(e.target.value)} min="0.01" max="1" step="0.01"
              className="w-full border border-gray-300 rounded-md px-3 py-2 text-sm dark:bg-gray-700 dark:border-gray-600 dark:text-white" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Investment Date</label>
            <input type="text" value={date} onChange={(e) => setDate(e.target.value)} placeholder="2026-Q3"
              className="w-full border border-gray-300 rounded-md px-3 py-2 text-sm dark:bg-gray-700 dark:border-gray-600 dark:text-white" />
          </div>
          <div className="md:col-span-2">
            <button type="submit" disabled={loading} aria-label="Generate return forecast"
              className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed">
              {loading ? 'Calculating…' : 'Generate Forecast'}
            </button>
          </div>
        </form>
        {error && <p className="mt-3 text-red-600 text-sm">{error}</p>}
      </div>

      {/* Results */}
      {result && (
        <div className="space-y-4">
          {/* Key metrics */}
          <div className="grid grid-cols-3 gap-4">
            {[
              { label: 'IRR', value: pct(result.returns?.irr) },
              { label: '5-Year ROI', value: `${(result.returns?.roi_5_year ?? 0).toFixed(2)}x` },
              { label: 'MOIC', value: `${(result.returns?.moic ?? 0).toFixed(2)}x` },
            ].map(({ label, value }) => (
              <div key={label} className="bg-white dark:bg-gray-800 shadow rounded-lg p-6 text-center">
                <p className="text-sm text-gray-500 dark:text-gray-400">{label}</p>
                <p className="text-3xl font-bold text-gray-900 dark:text-white">{value}</p>
              </div>
            ))}
          </div>

          {/* Scenarios */}
          <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6">
            <h3 className="font-semibold text-gray-900 dark:text-white mb-4">Scenario Analysis</h3>
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-gray-500 border-b dark:border-gray-700">
                  <th className="pb-2">Scenario</th><th className="pb-2">IRR</th><th className="pb-2">ROI</th>
                </tr>
              </thead>
              <tbody>
                {[
                  { name: '🟢 Best Case', data: result.scenarios?.best_case },
                  { name: '🔵 Base Case', data: result.scenarios?.base_case },
                  { name: '🔴 Worst Case', data: result.scenarios?.worst_case },
                ].map(({ name, data }) => (
                  <tr key={name} className="border-b dark:border-gray-700 last:border-0">
                    <td className="py-2 font-medium">{name}</td>
                    <td className="py-2">{pct(data?.irr)}</td>
                    <td className="py-2">{pct(data?.roi)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Risk Factors */}
          {result.risk_factors?.length > 0 && (
            <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6">
              <h3 className="font-semibold text-gray-900 dark:text-white mb-3">⚠️ Risk Factors</h3>
              <ul className="space-y-1">
                {result.risk_factors.map((risk, i) => (
                  <li key={i} className="text-sm text-gray-600 dark:text-gray-400 flex gap-2">
                    <span className="text-yellow-500 flex-shrink-0">•</span>{risk}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
