import { useState } from 'react'
import { discoverInvestors, listInvestors } from '../services/api'

const INVESTOR_TYPES = ['Private Equity', 'Family Office', 'Sports Fund', 'Institutional', 'High Net Worth Individual', 'Strategic Corporate', 'Venture Capital']

interface Investor {
  investor_id: string
  name: string
  type: string
  score: number
  recommended_approach: string
  contact_info: { primary_contact: string; title: string; email?: string; linkedin?: string }
  fit_analysis: {
    sports_history: { score: number; evidence: string }
    womens_sports_focus: { score: number; evidence: string }
    capacity: { score: number; aum: number; typical_check_size: number }
  }
}

export default function InvestorDiscovery() {
  const [selectedTypes, setSelectedTypes] = useState<string[]>([])
  const [minAum, setMinAum] = useState('')
  const [sportsOnly, setSportsOnly] = useState(false)
  const [womensOnly, setWomensOnly] = useState(false)
  const [limit, setLimit] = useState('20')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [investors, setInvestors] = useState<Investor[]>([])
  const [totalFound, setTotalFound] = useState<number | null>(null)
  const [selected, setSelected] = useState<Investor | null>(null)

  const toggleType = (t: string) =>
    setSelectedTypes((prev) => prev.includes(t) ? prev.filter((x) => x !== t) : [...prev, t])

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    try {
      const criteria: Record<string, unknown> = {}
      if (selectedTypes.length) criteria.investor_types = selectedTypes
      if (minAum) criteria.min_aum = parseFloat(minAum)
      if (sportsOnly) criteria.sports_focus = true
      if (womensOnly) criteria.womens_sports_experience = true

      const data = await discoverInvestors({ criteria, limit: parseInt(limit) })
      setInvestors(data.investors ?? [])
      setTotalFound(data.total_found ?? 0)
    } catch (err) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(msg || 'Discovery failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const handleLoadAll = async () => {
    setLoading(true)
    setError(null)
    try {
      const data = await listInvestors({ limit: 50 })
      setInvestors(data.investors ?? [])
      setTotalFound(data.total ?? 0)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to load investors.')
    } finally {
      setLoading(false)
    }
  }

  const scoreColor = (s: number) =>
    s >= 90 ? 'bg-green-100 text-green-800' : s >= 75 ? 'bg-blue-100 text-blue-800' : 'bg-yellow-100 text-yellow-800'

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6">
        <h1 className="text-2xl font-bold text-gray-900 dark:text-white mb-1">Investor Discovery</h1>
        <p className="text-gray-500 dark:text-gray-400 text-sm">
          Discover and score potential investors for WNBA and NWSL opportunities.
        </p>
      </div>

      {/* Search Form */}
      <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6">
        <form onSubmit={handleSearch} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">Investor Types</label>
            <div className="flex flex-wrap gap-2">
              {INVESTOR_TYPES.map((t) => (
                <button type="button" key={t} onClick={() => toggleType(t)}
                  className={`px-3 py-1 rounded-full text-xs font-medium border transition-colors ${
                    selectedTypes.includes(t) ? 'bg-blue-600 text-white border-blue-600' : 'bg-white text-gray-600 border-gray-300 dark:bg-gray-700 dark:text-gray-300 dark:border-gray-600'
                  }`}>
                  {t}
                </button>
              ))}
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Min AUM ($)</label>
              <input type="number" value={minAum} onChange={(e) => setMinAum(e.target.value)} placeholder="e.g. 1000000000"
                className="w-full border border-gray-300 rounded-md px-3 py-2 text-sm dark:bg-gray-700 dark:border-gray-600 dark:text-white" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Limit</label>
              <input type="number" value={limit} onChange={(e) => setLimit(e.target.value)} min="1" max="100"
                className="w-full border border-gray-300 rounded-md px-3 py-2 text-sm dark:bg-gray-700 dark:border-gray-600 dark:text-white" />
            </div>
            <div className="flex flex-col gap-2 justify-end">
              <label className="flex items-center gap-2 text-sm text-gray-700 dark:text-gray-300 cursor-pointer">
                <input type="checkbox" checked={sportsOnly} onChange={(e) => setSportsOnly(e.target.checked)} className="rounded" />
                Sports-focused only
              </label>
              <label className="flex items-center gap-2 text-sm text-gray-700 dark:text-gray-300 cursor-pointer">
                <input type="checkbox" checked={womensOnly} onChange={(e) => setWomensOnly(e.target.checked)} className="rounded" />
                Women's sports experience
              </label>
            </div>
          </div>

          <div className="flex gap-3">
            <button type="submit" disabled={loading} aria-label="Discover investors"
              className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed">
              {loading ? 'Searching…' : 'Discover Investors'}
            </button>
            <button type="button" onClick={handleLoadAll} disabled={loading}
              className="px-4 py-2 border border-gray-300 rounded-md text-sm font-medium text-gray-700 hover:bg-gray-50 dark:border-gray-600 dark:text-gray-300 dark:hover:bg-gray-700 disabled:opacity-50">
              View All Investors
            </button>
          </div>
        </form>
        {error && <p className="mt-3 text-red-600 text-sm">{error}</p>}
      </div>

      {/* Results */}
      {totalFound !== null && (
        <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-4">
          <p className="text-sm text-gray-500">{totalFound} investor{totalFound !== 1 ? 's' : ''} found</p>
        </div>
      )}

      {investors.length > 0 && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          {/* Investor list */}
          <div className="lg:col-span-1 space-y-2">
            {investors.map((inv) => (
              <button key={inv.investor_id} onClick={() => setSelected(inv)}
                className={`w-full text-left p-4 rounded-lg border transition-colors ${
                  selected?.investor_id === inv.investor_id
                    ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/20'
                    : 'border-gray-200 bg-white hover:border-gray-300 dark:border-gray-700 dark:bg-gray-800'
                }`}>
                <div className="flex justify-between items-start">
                  <div>
                    <p className="font-medium text-sm text-gray-900 dark:text-white">{inv.name}</p>
                    <p className="text-xs text-gray-500 mt-0.5">{inv.type}</p>
                  </div>
                  <span className={`px-2 py-0.5 rounded-full text-xs font-semibold ${scoreColor(inv.score)}`}>
                    {inv.score?.toFixed(0)}
                  </span>
                </div>
              </button>
            ))}
          </div>

          {/* Detail panel */}
          <div className="lg:col-span-2">
            {selected ? (
              <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6 space-y-4">
                <div className="flex justify-between items-start">
                  <div>
                    <h2 className="text-xl font-bold text-gray-900 dark:text-white">{selected.name}</h2>
                    <p className="text-gray-500 text-sm">{selected.type}</p>
                  </div>
                  <span className={`px-3 py-1 rounded-full text-sm font-semibold ${scoreColor(selected.score)}`}>
                    Score: {selected.score?.toFixed(0)}/100
                  </span>
                </div>

                <div className="grid grid-cols-3 gap-3">
                  {[
                    { label: 'Sports History', score: selected.fit_analysis?.sports_history?.score },
                    { label: "Women's Sports", score: selected.fit_analysis?.womens_sports_focus?.score },
                    { label: 'Capacity', score: selected.fit_analysis?.capacity?.score },
                  ].map(({ label, score }) => (
                    <div key={label} className="bg-gray-50 dark:bg-gray-700 rounded p-3 text-center">
                      <p className="text-xs text-gray-500 mb-1">{label}</p>
                      <p className="text-lg font-bold text-gray-900 dark:text-white">{score ?? '—'}</p>
                    </div>
                  ))}
                </div>

                <div>
                  <h4 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1">AUM &amp; Check Size</h4>
                  <p className="text-sm text-gray-600 dark:text-gray-400">
                    AUM: ${((selected.fit_analysis?.capacity?.aum ?? 0) / 1e9).toFixed(1)}B
                    {' · '}
                    Typical check: ${((selected.fit_analysis?.capacity?.typical_check_size ?? 0) / 1e6).toFixed(0)}M
                  </p>
                </div>

                <div>
                  <h4 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-1">Recommended Approach</h4>
                  <p className="text-sm text-gray-600 dark:text-gray-400">{selected.recommended_approach}</p>
                </div>

                <div className="border-t dark:border-gray-700 pt-4">
                  <h4 className="text-sm font-semibold text-gray-700 dark:text-gray-300 mb-2">Contact</h4>
                  <p className="text-sm font-medium text-gray-900 dark:text-white">{selected.contact_info?.primary_contact}</p>
                  <p className="text-xs text-gray-500">{selected.contact_info?.title}</p>
                  {selected.contact_info?.email && (
                    <a href={`mailto:${selected.contact_info.email}`} className="text-xs text-blue-600 hover:underline">{selected.contact_info.email}</a>
                  )}
                </div>
              </div>
            ) : (
              <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6 flex items-center justify-center h-full min-h-[200px]">
                <p className="text-gray-400 text-sm">Select an investor to view details</p>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
