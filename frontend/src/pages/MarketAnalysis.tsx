import { useState } from 'react'
import { analyzeMarket } from '../services/api'

// ── Constants ──────────────────────────────────────────────────────────────

const LEAGUES    = ['WNBA', 'NWSL'] as const
const TIMEFRAMES = [
  { value: '1Y',  label: '1 Year'   },
  { value: '3Y',  label: '3 Years'  },
  { value: '5Y',  label: '5 Years'  },
  { value: '10Y', label: '10 Years' },
] as const

// ── Types ──────────────────────────────────────────────────────────────────

interface AnalysisResult {
  league:           string
  investment_score: number
  recommendation:   string
  viewership:   { current: number; yoy_growth: number; trend: string; forecast_2027?: number }
  attendance:   { avg_per_game: number; yoy_growth: number; capacity_utilization: number }
  sponsorship:  { total_revenue: number; yoy_growth: number; major_sponsors: string[] }
  media_rights: { current_deal_value: number; expiration: string; projected_next_deal: number }
  sentiment:    { score: number; trending_topics: string[] }
}

// ── Helpers ────────────────────────────────────────────────────────────────

const fmt  = (n: number | undefined) => n != null ? n.toLocaleString() : '—'
const fmtM = (n: number | undefined) => n != null ? `$${n.toLocaleString()}M` : '—'
const pct  = (n: number | undefined) => n != null ? `${(n * 100).toFixed(1)}%` : '—'

/** Convert raw fraction (0.21) → "+21.0%" with colour class */
function growthClass(n: number | undefined): string {
  if (n == null) return 'text-ink-400'
  return n >= 0 ? 'text-pos-text' : 'text-neg-text'
}
function growthLabel(n: number | undefined): string {
  if (n == null) return '—'
  const s = `${n >= 0 ? '+' : ''}${(n * 100).toFixed(1)}%`
  return n >= 0 ? `${s} ↑` : `${s} ↓`
}

/** Score/10 → colour token */
function scoreColor(s: number): string {
  if (s >= 7) return 'text-pos-text'
  if (s >= 5) return 'text-accent-600'
  return 'text-neg-text'
}

/** Recommendation → pill classes */
const GRADE_CFG: Record<string, { pill: string; bar: string }> = {
  'Strong Buy': { pill: 'bg-pos       text-white',       bar: 'bg-pos-light  border-pos/30  text-pos-text'  },
  'Buy':        { pill: 'bg-accent-600 text-white',      bar: 'bg-accent-50  border-accent-200 text-accent-600' },
  'Hold':       { pill: 'bg-amber-500  text-white',      bar: 'bg-amber-50   border-amber-200 text-amber-700' },
  'Sell':       { pill: 'bg-neg        text-white',      bar: 'bg-neg-light  border-neg/30  text-neg-text'  },
}

// ── Sub-components ─────────────────────────────────────────────────────────

/** Single row in the metrics table */
function MetricRow({
  category, metric, value, growth, note, highlight,
}: {
  category: string
  metric: string
  value: string
  growth?: number
  note?: string
  highlight?: 'pos' | 'neg' | 'neutral'
}) {
  const valueCls =
    highlight === 'pos'     ? 'text-pos-text font-medium'
    : highlight === 'neg'   ? 'text-neg-text font-medium'
    : highlight === 'neutral' ? 'text-accent-600 font-medium'
    : 'text-ink-800 font-medium'

  return (
    <tr className="border-b border-ink-100 last:border-b-0 hover:bg-ink-50 transition-colors">
      <td className="px-4 py-3 text-xs font-semibold text-ink-400 uppercase tracking-[0.06em] whitespace-nowrap">
        {category}
      </td>
      <td className="px-4 py-3 text-sm text-ink-700">{metric}</td>
      <td className={`px-4 py-3 text-sm tabular-nums text-right ${valueCls}`}>{value}</td>
      <td className="px-4 py-3 text-sm tabular-nums text-right">
        {growth != null ? (
          <span className={growthClass(growth)}>{growthLabel(growth)}</span>
        ) : (
          <span className="text-ink-400">—</span>
        )}
      </td>
      <td className="px-4 py-3 text-xs text-ink-400 text-right">{note ?? ''}</td>
    </tr>
  )
}

/** Thin section divider row inside the table */
function SectionRow({ label }: { label: string }) {
  return (
    <tr className="bg-ink-50 border-b border-ink-150">
      <td colSpan={5} className="px-4 py-2 text-2xs font-semibold text-ink-500 uppercase tracking-[0.07em]">
        {label}
      </td>
    </tr>
  )
}

/** Loading skeleton for the results area */
function ResultsSkeleton() {
  return (
    <div className="space-y-4 mt-2">
      {/* Score hero */}
      <div className="skeleton h-[72px] rounded-lg" />
      {/* Table */}
      <div className="bg-white border border-ink-200 rounded-lg overflow-hidden shadow-card">
        <div className="px-5 pt-4 pb-3 border-b border-ink-100">
          <div className="skeleton h-4 w-40 rounded" />
        </div>
        <div className="p-4 space-y-2.5">
          {[1,2,3,4,5,6,7,8].map(i => (
            <div key={i} className="skeleton h-9 rounded" />
          ))}
        </div>
      </div>
      {/* Sentiment */}
      <div className="skeleton h-24 rounded-lg" />
    </div>
  )
}

// ── Main component ─────────────────────────────────────────────────────────

export default function MarketAnalysis() {
  const [league,    setLeague]    = useState<typeof LEAGUES[number]>('WNBA')
  const [timeframe, setTimeframe] = useState('5Y')
  const [loading,   setLoading]   = useState(false)
  const [error,     setError]     = useState<string | null>(null)
  const [result,    setResult]    = useState<AnalysisResult | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    try {
      setResult(await analyzeMarket({ league, timeframe }))
    } catch (err) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(msg || 'Analysis failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  const gradeCfg = result ? (GRADE_CFG[result.recommendation] ?? GRADE_CFG['Hold']) : null

  return (
    <div className="space-y-5">

      {/* ── PAGE HEADER ────────────────────────────────────────────────────── */}
      <div className="page-header">
        <h1>Market Analysis</h1>
        <p>AI-powered analysis of viewership, attendance, sponsorship, and media rights for women's professional sports.</p>
      </div>

      {/* ── ANALYSIS INPUTS ─────────────────────────────────────────────────── */}
      <div className="card">
        <form onSubmit={handleSubmit}>
          <div className="flex flex-wrap gap-4 items-end">
            {/* League */}
            <div>
              <label className="input-label">League</label>
              <select
                value={league}
                onChange={e => setLeague(e.target.value as typeof LEAGUES[number])}
                className="input w-28"
              >
                {LEAGUES.map(l => <option key={l} value={l}>{l}</option>)}
              </select>
            </div>

            {/* Timeframe */}
            <div>
              <label className="input-label">Timeframe</label>
              <select
                value={timeframe}
                onChange={e => setTimeframe(e.target.value)}
                className="input w-32"
              >
                {TIMEFRAMES.map(t => <option key={t.value} value={t.value}>{t.label}</option>)}
              </select>
            </div>

            {/* Submit */}
            <button type="submit" disabled={loading} className="btn-primary">
              {loading ? (
                <><span className="spinner" /> Running…</>
              ) : (
                <>
                  <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round"
                      d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                  </svg>
                  Run Analysis
                </>
              )}
            </button>
          </div>

          {/* Error */}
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
        </form>
      </div>

      {/* ── LOADING STATE ───────────────────────────────────────────────────── */}
      {loading && <ResultsSkeleton />}

      {/* ── RESULTS ─────────────────────────────────────────────────────────── */}
      {!loading && result && (
        <div className="space-y-4">

          {/* ── RECOMMENDATION HERO ─────────────────────────────────────────── */}
          <div className={`flex items-center justify-between gap-4 flex-wrap rounded-lg border px-5 py-4 ${gradeCfg!.bar}`}>
            {/* Score */}
            <div className="flex items-baseline gap-2">
              <span className={`text-3xl font-semibold tabular-nums tracking-tight ${scoreColor(result.investment_score)}`}>
                {result.investment_score.toFixed(1)}
              </span>
              <span className="text-sm text-ink-400">/10</span>
              <span className="text-sm text-ink-500 ml-1">Investment Score — {result.league}</span>
            </div>
            {/* Recommendation pill */}
            <span className={`text-sm font-semibold px-4 py-1.5 rounded-md ${gradeCfg!.pill}`}>
              {result.recommendation}
            </span>
          </div>

          {/* ── MARKET DATA TABLE ────────────────────────────────────────────── */}
          <div className="bg-white border border-ink-200 rounded-lg overflow-hidden shadow-card">

            {/* Table header */}
            <div className="px-5 pt-4 pb-3 border-b border-ink-100 flex items-center justify-between">
              <div>
                <h2 className="text-sm font-semibold text-ink-800">Market Data</h2>
                <p className="text-xs text-ink-400 mt-0.5">
                  {result.league} · {TIMEFRAMES.find(t => t.value === timeframe)?.label ?? timeframe} analysis
                </p>
              </div>
              <div className="flex items-center gap-3 text-xs text-ink-400">
                <span className="flex items-center gap-1">
                  <span className="inline-block w-2 h-2 rounded-sm bg-pos-light border border-pos/30" />
                  Positive
                </span>
                <span className="flex items-center gap-1">
                  <span className="inline-block w-2 h-2 rounded-sm bg-accent-100 border border-accent-200" />
                  Neutral
                </span>
                <span className="flex items-center gap-1">
                  <span className="inline-block w-2 h-2 rounded-sm bg-neg-light border border-neg/30" />
                  Negative
                </span>
              </div>
            </div>

            {/* Table */}
            <div className="overflow-x-auto">
              <table className="w-full text-sm border-collapse">
                <thead>
                  <tr className="border-b-2 border-ink-150">
                    <th className="text-left text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-4 py-2.5 w-28">
                      Category
                    </th>
                    <th className="text-left text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-4 py-2.5">
                      Metric
                    </th>
                    <th className="text-right text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-4 py-2.5">
                      Value
                    </th>
                    <th className="text-right text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-4 py-2.5">
                      YoY
                    </th>
                    <th className="text-right text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-4 py-2.5">
                      Note
                    </th>
                  </tr>
                </thead>
                <tbody>

                  {/* Viewership */}
                  <SectionRow label="Viewership" />
                  <MetricRow
                    category="TV / Stream"
                    metric="Average Viewers per Game"
                    value={fmt(result.viewership?.current)}
                    growth={result.viewership?.yoy_growth}
                    note={result.viewership?.trend ? `Trend: ${result.viewership.trend}` : undefined}
                    highlight={
                      (result.viewership?.yoy_growth ?? 0) >= 0.1 ? 'pos'
                      : (result.viewership?.yoy_growth ?? 0) >= 0 ? 'neutral'
                      : 'neg'
                    }
                  />
                  {result.viewership?.forecast_2027 != null && (
                    <MetricRow
                      category="TV / Stream"
                      metric="2027 Viewership Forecast"
                      value={fmt(result.viewership.forecast_2027)}
                      note="AI projection"
                      highlight="neutral"
                    />
                  )}

                  {/* Attendance */}
                  <SectionRow label="Attendance" />
                  <MetricRow
                    category="In-Stadium"
                    metric="Average Attendance per Game"
                    value={fmt(result.attendance?.avg_per_game)}
                    growth={result.attendance?.yoy_growth}
                    highlight={
                      (result.attendance?.yoy_growth ?? 0) >= 0.1 ? 'pos'
                      : (result.attendance?.yoy_growth ?? 0) >= 0 ? 'neutral'
                      : 'neg'
                    }
                  />
                  <MetricRow
                    category="In-Stadium"
                    metric="Capacity Utilization"
                    value={pct(result.attendance?.capacity_utilization)}
                    highlight={
                      (result.attendance?.capacity_utilization ?? 0) >= 0.85 ? 'pos'
                      : (result.attendance?.capacity_utilization ?? 0) >= 0.6  ? 'neutral'
                      : 'neg'
                    }
                  />

                  {/* Sponsorship */}
                  <SectionRow label="Sponsorship" />
                  <MetricRow
                    category="Revenue"
                    metric="Total Sponsorship Revenue"
                    value={fmtM(result.sponsorship?.total_revenue)}
                    growth={result.sponsorship?.yoy_growth}
                    highlight={
                      (result.sponsorship?.yoy_growth ?? 0) >= 0.1 ? 'pos'
                      : (result.sponsorship?.yoy_growth ?? 0) >= 0 ? 'neutral'
                      : 'neg'
                    }
                  />
                  <MetricRow
                    category="Partners"
                    metric="Key Sponsors"
                    value={result.sponsorship?.major_sponsors?.slice(0, 4).join(', ') ?? '—'}
                    highlight="neutral"
                  />

                  {/* Media Rights */}
                  <SectionRow label="Media Rights" />
                  <MetricRow
                    category="Current Deal"
                    metric="Deal Value"
                    value={fmtM(result.media_rights?.current_deal_value)}
                    note={result.media_rights?.expiration ? `Expires ${result.media_rights.expiration}` : undefined}
                    highlight="neutral"
                  />
                  <MetricRow
                    category="Renewal"
                    metric="Projected Next Deal"
                    value={fmtM(result.media_rights?.projected_next_deal)}
                    note="AI projection"
                    highlight={
                      (result.media_rights?.projected_next_deal ?? 0) >
                      (result.media_rights?.current_deal_value ?? 0)
                        ? 'pos' : 'neutral'
                    }
                  />

                </tbody>
              </table>
            </div>

            {/* Table source footer */}
            <div className="px-5 py-2.5 border-t border-ink-100 bg-ink-50">
              <p className="text-2xs text-ink-400">
                Source: ESPN, league official data, AI-compiled market research · YoY = year-over-year change
              </p>
            </div>
          </div>

          {/* ── AI INSIGHTS (Sentiment) ──────────────────────────────────────── */}
          <div className="bg-white border border-ink-200 rounded-lg overflow-hidden shadow-card">

            <div className="px-5 pt-4 pb-3 border-b border-ink-100">
              <h2 className="text-sm font-semibold text-ink-800">AI Insights</h2>
              <p className="text-xs text-ink-400 mt-0.5">Social sentiment and trending topics from market intelligence</p>
            </div>

            <div className="px-5 py-4 flex flex-wrap gap-6 items-start">

              {/* Sentiment score */}
              <div className="flex-shrink-0">
                <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.06em] mb-1.5">
                  Sentiment Score
                </p>
                <div className="flex items-baseline gap-1">
                  <span className={`text-3xl font-semibold tabular-nums tracking-tight ${scoreColor((result.sentiment?.score ?? 0) * 10)}`}>
                    {((result.sentiment?.score ?? 0) * 100).toFixed(0)}
                  </span>
                  <span className="text-sm text-ink-400">/100</span>
                </div>
                <div className="mt-2 w-40 h-1.5 bg-ink-100 rounded-full overflow-hidden">
                  <div
                    className={`h-full rounded-full ${
                      (result.sentiment?.score ?? 0) >= 0.7 ? 'bg-pos'
                      : (result.sentiment?.score ?? 0) >= 0.4 ? 'bg-accent-600'
                      : 'bg-neg'
                    }`}
                    style={{ width: `${Math.min(100, (result.sentiment?.score ?? 0) * 100)}%` }}
                  />
                </div>
              </div>

              {/* Divider */}
              <div className="hidden sm:block w-px self-stretch bg-ink-100" />

              {/* Trending topics */}
              <div className="flex-1 min-w-0">
                <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.06em] mb-2">
                  Trending Topics
                </p>
                <div className="flex flex-wrap gap-1.5">
                  {result.sentiment?.trending_topics?.map(topic => (
                    <span key={topic} className="badge badge-outline">{topic}</span>
                  ))}
                  {(!result.sentiment?.trending_topics?.length) && (
                    <span className="text-sm text-ink-400">No trending topics data</span>
                  )}
                </div>
              </div>
            </div>

            {/* Source footer */}
            <div className="px-5 py-2.5 border-t border-ink-100 bg-ink-50">
              <p className="text-2xs text-ink-400">
                Source: Google Trends, social media analysis · Juggernaut AI — GPT-4o
              </p>
            </div>
          </div>

          {/* ── SOURCES ─────────────────────────────────────────────────────── */}
          <div className="bg-white border border-ink-200 rounded-lg px-5 py-4 shadow-card">
            <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.06em] mb-3">
              Data Sources
            </p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-x-8 gap-y-1.5">
              {[
                { label: 'Viewership',   source: 'ESPN, Nielsen, league official stats' },
                { label: 'Attendance',   source: 'League official data, venue reports' },
                { label: 'Sponsorship',  source: 'IEG / Sponsorship.com, press releases' },
                { label: 'Media Rights', source: 'Sports Business Journal, deal filings' },
                { label: 'Sentiment',    source: 'Google Trends, social media indices' },
                { label: 'AI Analysis',  source: 'Juggernaut AI — GPT-4o, 2024 data' },
              ].map(({ label, source }) => (
                <div key={label} className="flex items-baseline gap-2 text-xs">
                  <span className="font-medium text-ink-600 w-24 flex-shrink-0">{label}</span>
                  <span className="text-ink-400">{source}</span>
                </div>
              ))}
            </div>
          </div>

        </div>
      )}

      {/* ── EMPTY STATE (no analysis yet) ───────────────────────────────────── */}
      {!loading && !result && !error && (
        <div className="bg-white border border-ink-200 rounded-lg py-14 text-center shadow-card">
          <div className="w-10 h-10 rounded-md bg-ink-100 flex items-center justify-center mx-auto mb-3">
            <svg className="w-5 h-5 text-ink-300" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
              <path strokeLinecap="round" strokeLinejoin="round"
                d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
          </div>
          <p className="text-sm font-medium text-ink-600">No analysis run yet</p>
          <p className="text-xs text-ink-400 mt-1">
            Select a league and timeframe above, then click Run Analysis.
          </p>
        </div>
      )}

    </div>
  )
}

// Made with Bob
