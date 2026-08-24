import { useState } from 'react'
import { discoverInvestors, listInvestors } from '../services/api'

// ── Constants ──────────────────────────────────────────────────────────────

const INVESTOR_TYPES = [
  'Private Equity', 'Family Office', 'Sports Fund',
  'Institutional', 'High Net Worth Individual', 'Strategic Corporate', 'Venture Capital',
]

// ── Types ──────────────────────────────────────────────────────────────────

interface FitDimension  { score: number; evidence?: string; investments?: string[]; location?: string; connections?: string }
interface Investor {
  investor_id:  string
  name:         string
  type:         string
  score:        number
  recommended_approach: string
  key_value_props?:      string[]
  potential_objections?: string[]
  contact_info: {
    primary_contact: string
    title:           string
    email?:          string
    linkedin?:       string
    website?:        string
  }
  fit_analysis: {
    sports_history:      FitDimension
    womens_sports_focus: FitDimension
    capacity:            FitDimension & { aum: number; typical_check_size: number }
    geographic?:         FitDimension
    network?:            FitDimension
  }
}

// ── Helpers ────────────────────────────────────────────────────────────────

function fmtAum(n: number): string {
  if (n >= 1e12) return `$${(n / 1e12).toFixed(1)}T`
  if (n >= 1e9)  return `$${(n / 1e9).toFixed(1)}B`
  if (n >= 1e6)  return `$${(n / 1e6).toFixed(0)}M`
  return `$${n.toLocaleString()}`
}

/** Overall score 0–100 → colour classes */
function scoreConfig(s: number): { text: string; bg: string; bar: string; label: string } {
  if (s >= 85) return { text: 'text-pos-text',   bg: 'bg-pos-light text-pos-text',   bar: 'bg-pos',       label: 'Strong Fit'   }
  if (s >= 70) return { text: 'text-accent-600',  bg: 'bg-accent-100 text-accent-600', bar: 'bg-accent-600', label: 'Good Fit'     }
  if (s >= 55) return { text: 'text-amber-700',   bg: 'bg-amber-100 text-amber-700',  bar: 'bg-amber-400',  label: 'Moderate Fit' }
  return        { text: 'text-neg-text',    bg: 'bg-neg-light text-neg-text',   bar: 'bg-neg',       label: 'Weak Fit'     }
}

/** Sub-score bar (0–100) */
function subScoreBar(s: number) {
  if (s >= 80) return 'bg-pos'
  if (s >= 55) return 'bg-accent-600'
  return 'bg-amber-400'
}

// ── Sub-components ─────────────────────────────────────────────────────────

function ScoreBar({ label, value }: { label: string; value?: number }) {
  const w    = Math.min(100, Math.max(0, value ?? 0))
  const bar  = subScoreBar(w)
  return (
    <div>
      <div className="flex justify-between items-center mb-1.5">
        <span className="text-xs text-ink-500">{label}</span>
        <span className="text-xs font-medium text-ink-700 tabular-nums">{value ?? '—'}<span className="text-ink-400">/100</span></span>
      </div>
      <div className="h-1.5 bg-ink-100 rounded-full overflow-hidden">
        <div className={`h-full ${bar} rounded-full`} style={{ width: `${w}%` }} />
      </div>
    </div>
  )
}

/** Results-area skeleton */
function TableSkeleton() {
  return (
    <div className="bg-white border border-ink-200 rounded-lg overflow-hidden shadow-card">
      <div className="px-5 pt-4 pb-3 border-b border-ink-100">
        <div className="skeleton h-4 w-40 rounded" />
      </div>
      <div className="divide-y divide-ink-100">
        {[1, 2, 3, 4, 5].map(i => (
          <div key={i} className="flex items-center gap-4 px-4 py-3">
            <div className="skeleton h-3 w-4 rounded flex-shrink-0" />
            <div className="flex-1 space-y-1.5">
              <div className="skeleton h-3.5 w-36 rounded" />
              <div className="skeleton h-3 w-24 rounded" />
            </div>
            <div className="skeleton h-3 w-16 rounded flex-shrink-0" />
            <div className="skeleton h-3 w-16 rounded flex-shrink-0" />
            <div className="skeleton h-5 w-10 rounded flex-shrink-0" />
          </div>
        ))}
      </div>
    </div>
  )
}

// ── Main component ─────────────────────────────────────────────────────────

export default function InvestorDiscovery() {
  const [selectedTypes, setSelectedTypes] = useState<string[]>([])
  const [minAum,        setMinAum]        = useState('')
  const [sportsOnly,    setSportsOnly]    = useState(false)
  const [womensOnly,    setWomensOnly]    = useState(false)
  const [limit,         setLimit]         = useState('20')
  const [loading,       setLoading]       = useState(false)
  const [error,         setError]         = useState<string | null>(null)
  const [investors,     setInvestors]     = useState<Investor[]>([])
  const [totalFound,    setTotalFound]    = useState<number | null>(null)
  const [selected,      setSelected]      = useState<Investor | null>(null)

  const toggle = (t: string) =>
    setSelectedTypes(p => p.includes(t) ? p.filter(x => x !== t) : [...p, t])

  const search = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true); setError(null); setSelected(null)
    try {
      const criteria: Record<string, unknown> = {}
      if (selectedTypes.length) criteria.investor_types           = selectedTypes
      if (minAum)               criteria.min_aum                  = parseFloat(minAum)
      if (sportsOnly)           criteria.sports_focus              = true
      if (womensOnly)           criteria.womens_sports_experience  = true
      const data = await discoverInvestors({ criteria, limit: parseInt(limit) })
      setInvestors(data.investors ?? [])
      setTotalFound(data.total_found ?? 0)
    } catch (err) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(msg || 'Discovery failed. Please try again.')
    } finally { setLoading(false) }
  }

  const loadAll = async () => {
    setLoading(true); setError(null); setSelected(null)
    try {
      const data = await listInvestors({ limit: 50 })
      setInvestors(data.investors ?? [])
      setTotalFound(data.total ?? 0)
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(msg || 'Failed to load investors.')
    } finally { setLoading(false) }
  }

  return (
    <div className="space-y-5">

      {/* ── PAGE HEADER ─────────────────────────────────────────────────────── */}
      <div className="page-header">
        <h1>Investor Discovery</h1>
        <p>AI-scored investor profiles ranked by fit for WNBA and NWSL investment opportunities.</p>
      </div>

      {/* ── SEARCH / FILTERS ─────────────────────────────────────────────────── */}
      <div className="card">
        <form onSubmit={search} className="space-y-4">

          {/* Investor type toggles */}
          <div>
            <label className="input-label mb-2 block">Investor Type</label>
            <div className="flex flex-wrap gap-1.5">
              {INVESTOR_TYPES.map(t => (
                <button
                  type="button"
                  key={t}
                  onClick={() => toggle(t)}
                  className={`px-2.5 py-1 rounded text-xs font-medium border transition-colors duration-100 ${
                    selectedTypes.includes(t)
                      ? 'bg-accent-600 text-white border-accent-600'
                      : 'bg-white text-ink-600 border-ink-200 hover:border-ink-300 hover:bg-ink-50'
                  }`}
                >
                  {t}
                </button>
              ))}
            </div>
          </div>

          {/* Numeric + boolean filters */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <label className="input-label">Min AUM ($)</label>
              <input
                type="number"
                value={minAum}
                onChange={e => setMinAum(e.target.value)}
                placeholder="1,000,000,000"
                className="input"
              />
            </div>
            <div>
              <label className="input-label">Max Results</label>
              <input
                type="number"
                value={limit}
                onChange={e => setLimit(e.target.value)}
                min="1" max="100"
                className="input"
              />
            </div>
            <div className="flex items-end pb-0.5">
              <label className="flex items-center gap-2 text-sm text-ink-700 cursor-pointer select-none">
                <input
                  type="checkbox"
                  checked={sportsOnly}
                  onChange={e => setSportsOnly(e.target.checked)}
                  className="w-3.5 h-3.5 rounded border-ink-300 text-accent-600 focus:ring-accent-500"
                />
                Sports-focused
              </label>
            </div>
            <div className="flex items-end pb-0.5">
              <label className="flex items-center gap-2 text-sm text-ink-700 cursor-pointer select-none">
                <input
                  type="checkbox"
                  checked={womensOnly}
                  onChange={e => setWomensOnly(e.target.checked)}
                  className="w-3.5 h-3.5 rounded border-ink-300 text-accent-600 focus:ring-accent-500"
                />
                Women's sports exp.
              </label>
            </div>
          </div>

          {/* Actions */}
          <div className="flex gap-2">
            <button type="submit" disabled={loading} className="btn-primary">
              {loading ? (
                <><span className="spinner" /> Searching…</>
              ) : (
                <>
                  <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round"
                      d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                  </svg>
                  Search Investors
                </>
              )}
            </button>
            <button type="button" onClick={loadAll} disabled={loading} className="btn-secondary">
              View All
            </button>
          </div>
        </form>

        {error && (
          <div className="alert-error mt-4 text-xs">
            <svg className="w-3.5 h-3.5 flex-shrink-0 mt-px" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd"
                d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                clipRule="evenodd" />
            </svg>
            {error}
          </div>
        )}
      </div>

      {/* ── LOADING ─────────────────────────────────────────────────────────── */}
      {loading && <TableSkeleton />}

      {/* ── RESULTS COUNT ───────────────────────────────────────────────────── */}
      {!loading && totalFound !== null && (
        <div className="flex items-center justify-between">
          <p className="text-sm text-ink-500">
            <span className="font-medium text-ink-800">{totalFound}</span>{' '}
            investor{totalFound !== 1 ? 's' : ''} found
            {totalFound > 0 && <span className="text-ink-400"> · sorted by AI fit score</span>}
          </p>
          <div className="flex items-center gap-3 text-xs text-ink-400">
            <span className="flex items-center gap-1">
              <span className="w-2 h-2 rounded-sm inline-block bg-pos-light border border-pos/30" />
              Strong Fit ≥85
            </span>
            <span className="flex items-center gap-1">
              <span className="w-2 h-2 rounded-sm inline-block bg-accent-100 border border-accent-200" />
              Good Fit ≥70
            </span>
            <span className="flex items-center gap-1">
              <span className="w-2 h-2 rounded-sm inline-block bg-neg-light border border-neg/30" />
              Weak Fit &lt;55
            </span>
          </div>
        </div>
      )}

      {/* ── INVESTOR RESULTS TABLE ───────────────────────────────────────────── */}
      {!loading && investors.length > 0 && (
        <div className="bg-white border border-ink-200 rounded-lg overflow-hidden shadow-card">

          {/* Table header */}
          <div className="px-5 pt-4 pb-3 border-b border-ink-100 flex items-center justify-between">
            <div>
              <h2 className="text-sm font-semibold text-ink-800">Investor Results</h2>
              <p className="text-xs text-ink-400 mt-0.5">Click a row to view full fit analysis and AI recommendation</p>
            </div>
          </div>

          {/* Table */}
          <div className="overflow-x-auto">
            <table className="w-full text-sm border-collapse">
              <thead>
                <tr className="border-b-2 border-ink-150">
                  <th className="text-left text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-4 py-2.5 w-8">#</th>
                  <th className="text-left text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-4 py-2.5">Investor</th>
                  <th className="text-left text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-4 py-2.5">Type</th>
                  <th className="text-right text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-4 py-2.5">AUM</th>
                  <th className="text-right text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-4 py-2.5">Check Size</th>
                  <th className="text-center text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-4 py-2.5">AI Score</th>
                  <th className="text-left text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-4 py-2.5">Fit</th>
                </tr>
              </thead>
              <tbody>
                {investors.map((inv, idx) => {
                  const active = selected?.investor_id === inv.investor_id
                  const cfg    = scoreConfig(inv.score)
                  const aum    = inv.fit_analysis?.capacity?.aum
                  const chk    = inv.fit_analysis?.capacity?.typical_check_size
                  return (
                    <tr
                      key={inv.investor_id}
                      onClick={() => setSelected(active ? null : inv)}
                      className={`border-b border-ink-100 last:border-b-0 cursor-pointer transition-colors ${
                        active ? 'bg-accent-50' : 'hover:bg-ink-50'
                      }`}
                    >
                      {/* Rank */}
                      <td className="px-4 py-3 text-xs text-ink-400 tabular-nums">{idx + 1}</td>

                      {/* Name */}
                      <td className="px-4 py-3">
                        <p className={`font-medium leading-none ${active ? 'text-accent-700' : 'text-ink-900'}`}>
                          {inv.name}
                        </p>
                        {inv.contact_info?.primary_contact && (
                          <p className="text-xs text-ink-400 mt-0.5">{inv.contact_info.primary_contact}</p>
                        )}
                      </td>

                      {/* Type */}
                      <td className="px-4 py-3 text-xs text-ink-500 whitespace-nowrap">{inv.type}</td>

                      {/* AUM */}
                      <td className="px-4 py-3 text-sm tabular-nums text-ink-700 text-right whitespace-nowrap">
                        {aum ? fmtAum(aum) : '—'}
                      </td>

                      {/* Check size */}
                      <td className="px-4 py-3 text-sm tabular-nums text-ink-500 text-right whitespace-nowrap">
                        {chk ? fmtAum(chk) : '—'}
                      </td>

                      {/* Score pill */}
                      <td className="px-4 py-3 text-center">
                        <span className={`inline-block text-xs font-semibold px-2 py-0.5 rounded tabular-nums ${cfg.bg}`}>
                          {inv.score?.toFixed(0)}
                        </span>
                      </td>

                      {/* Fit label */}
                      <td className="px-4 py-3">
                        <span className={`text-xs font-medium ${cfg.text}`}>{cfg.label}</span>
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>

          {/* Source footer */}
          <div className="px-5 py-2.5 border-t border-ink-100 bg-ink-50">
            <p className="text-2xs text-ink-400">
              Source: Public records, Crunchbase, PitchBook · AI scores generated by Juggernaut AI — GPT-4o
            </p>
          </div>
        </div>
      )}

      {/* ── EMPTY STATE ─────────────────────────────────────────────────────── */}
      {!loading && !error && investors.length === 0 && totalFound === null && (
        <div className="bg-white border border-ink-200 rounded-lg py-14 text-center shadow-card">
          <div className="w-10 h-10 rounded-md bg-ink-100 flex items-center justify-center mx-auto mb-3">
            <svg className="w-5 h-5 text-ink-300" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
              <path strokeLinecap="round" strokeLinejoin="round"
                d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z" />
            </svg>
          </div>
          <p className="text-sm font-medium text-ink-600">No investors discovered yet</p>
          <p className="text-xs text-ink-400 mt-1">Use the filters above to search or click View All.</p>
        </div>
      )}

      {/* ── SELECTED INVESTOR DETAILS ────────────────────────────────────────── */}
      {!loading && selected && (
        <div className="bg-white border border-ink-200 rounded-lg overflow-hidden shadow-card">

          {/* Detail header — score hero banner */}
          {(() => {
            const cfg = scoreConfig(selected.score)
            return (
              <div className={`flex items-center justify-between gap-4 flex-wrap px-5 py-4 border-b border-ink-200 ${
                selected.score >= 85 ? 'bg-pos-light'
                : selected.score >= 70 ? 'bg-accent-50'
                : selected.score >= 55 ? 'bg-amber-50'
                : 'bg-neg-light'
              }`}>
                <div>
                  <h2 className="text-base font-semibold text-ink-900 tracking-tight">{selected.name}</h2>
                  <p className="text-sm text-ink-500 mt-0.5">{selected.type}</p>
                </div>
                <div className="flex items-center gap-3">
                  <div className="text-right">
                    <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.06em]">AI Fit Score</p>
                    <div className="flex items-baseline gap-1 mt-0.5">
                      <span className={`text-2xl font-semibold tabular-nums tracking-tight ${cfg.text}`}>
                        {selected.score?.toFixed(0)}
                      </span>
                      <span className="text-sm text-ink-400">/100</span>
                    </div>
                  </div>
                  <span className={`text-sm font-semibold px-3 py-1.5 rounded-md ${cfg.bg}`}>
                    {cfg.label}
                  </span>
                </div>
              </div>
            )
          })()}

          <div className="grid grid-cols-1 lg:grid-cols-5 divide-y lg:divide-y-0 lg:divide-x divide-ink-100">

            {/* ── LEFT: Fit Analysis ────────────────────────────────────────── */}
            <div className="lg:col-span-3 p-5 space-y-5">

              {/* Score breakdown table */}
              <div>
                <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.06em] mb-3">
                  Score Breakdown
                </p>
                <div className="space-y-3">
                  <ScoreBar label="Sports Investment History" value={selected.fit_analysis?.sports_history?.score} />
                  <ScoreBar label="Women's Sports Focus"       value={selected.fit_analysis?.womens_sports_focus?.score} />
                  <ScoreBar label="Investment Capacity"        value={selected.fit_analysis?.capacity?.score} />
                  {selected.fit_analysis?.geographic && (
                    <ScoreBar label="Geographic Alignment"     value={selected.fit_analysis.geographic.score} />
                  )}
                  {selected.fit_analysis?.network && (
                    <ScoreBar label="Network Strength"         value={selected.fit_analysis.network.score} />
                  )}
                </div>
              </div>

              {/* Capacity metrics */}
              <div className="grid grid-cols-2 gap-3">
                <div className="bg-ink-50 border border-ink-100 rounded-md px-4 py-3">
                  <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.06em] mb-1">AUM</p>
                  <p className="text-lg font-semibold text-ink-900 tabular-nums tracking-tight">
                    {fmtAum(selected.fit_analysis?.capacity?.aum ?? 0)}
                  </p>
                </div>
                <div className="bg-ink-50 border border-ink-100 rounded-md px-4 py-3">
                  <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.06em] mb-1">Typical Check</p>
                  <p className="text-lg font-semibold text-ink-900 tabular-nums tracking-tight">
                    {fmtAum(selected.fit_analysis?.capacity?.typical_check_size ?? 0)}
                  </p>
                </div>
              </div>

              {/* Evidence rows */}
              {[
                { label: 'Sports History',      text: selected.fit_analysis?.sports_history?.evidence },
                { label: "Women's Sports Focus", text: selected.fit_analysis?.womens_sports_focus?.evidence },
                { label: 'Geographic Fit',       text: selected.fit_analysis?.geographic?.location },
                { label: 'Network',              text: selected.fit_analysis?.network?.connections },
              ].filter(r => r.text).map(({ label, text }) => (
                <div key={label}>
                  <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.06em] mb-1">{label}</p>
                  <p className="text-sm text-ink-600 leading-relaxed">{text}</p>
                </div>
              ))}

              {/* Past investments list */}
              {(selected.fit_analysis?.sports_history?.investments?.length ?? 0) > 0 && (
                <div>
                  <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.06em] mb-2">
                    Investment History
                  </p>
                  <ul className="space-y-1">
                    {selected.fit_analysis.sports_history.investments!.map((inv, i) => (
                      <li key={i} className="flex items-start gap-2 text-sm text-ink-600">
                        <span className="text-ink-300 flex-shrink-0 mt-0.5">—</span>
                        {inv}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>

            {/* ── RIGHT: AI Recommendation ─────────────────────────────────── */}
            <div className="lg:col-span-2 p-5 space-y-5">

              {/* Recommended approach */}
              <div>
                <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.06em] mb-2">
                  AI Recommended Approach
                </p>
                <div className="border-l-2 border-accent-500 pl-3">
                  <p className="text-sm text-ink-600 leading-relaxed">{selected.recommended_approach}</p>
                </div>
              </div>

              {/* Key value propositions */}
              {(selected.key_value_props?.length ?? 0) > 0 && (
                <div>
                  <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.06em] mb-2">
                    Key Value Propositions
                  </p>
                  <ul className="space-y-1.5">
                    {selected.key_value_props!.map((prop, i) => (
                      <li key={i} className="flex items-start gap-2 text-sm text-ink-600">
                        <svg className="w-3.5 h-3.5 text-pos flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                          <path fillRule="evenodd"
                            d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                            clipRule="evenodd" />
                        </svg>
                        {prop}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Potential objections */}
              {(selected.potential_objections?.length ?? 0) > 0 && (
                <div>
                  <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.06em] mb-2">
                    Potential Objections
                  </p>
                  <ul className="space-y-1.5">
                    {selected.potential_objections!.map((obj, i) => (
                      <li key={i} className="flex items-start gap-2 text-sm text-ink-600">
                        <svg className="w-3.5 h-3.5 text-amber-500 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                          <path fillRule="evenodd"
                            d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
                            clipRule="evenodd" />
                        </svg>
                        {obj}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {/* Contact */}
              <div className="border-t border-ink-100 pt-4">
                <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.06em] mb-2">Key Contact</p>
                <p className="text-sm font-medium text-ink-900">{selected.contact_info?.primary_contact}</p>
                <p className="text-xs text-ink-500 mt-0.5">{selected.contact_info?.title}</p>
                <div className="mt-2 flex flex-col gap-1">
                  {selected.contact_info?.email && (
                    <a href={`mailto:${selected.contact_info.email}`}
                       className="inline-flex items-center gap-1.5 text-xs text-accent-600 hover:underline">
                      <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                        <path strokeLinecap="round" strokeLinejoin="round"
                          d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                      </svg>
                      {selected.contact_info.email}
                    </a>
                  )}
                  {selected.contact_info?.website && (
                    <a href={selected.contact_info.website} target="_blank" rel="noopener noreferrer"
                       className="inline-flex items-center gap-1.5 text-xs text-accent-600 hover:underline">
                      <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                        <path strokeLinecap="round" strokeLinejoin="round"
                          d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                      </svg>
                      Website
                    </a>
                  )}
                </div>
              </div>

              {/* Source footer */}
              <div className="border-t border-ink-100 pt-3">
                <p className="text-2xs text-ink-400">
                  AI analysis: Juggernaut AI — GPT-4o · Source: public records
                </p>
              </div>
            </div>
          </div>
        </div>
      )}

    </div>
  )
}

// Made with Bob
