import { useState } from 'react'
import { predictReturns } from '../services/api'

// ── Constants ──────────────────────────────────────────────────────────────

const LEAGUES = ['WNBA', 'NWSL'] as const

// ── Types ──────────────────────────────────────────────────────────────────

interface ReturnResult {
  investment_scenario: { initial_investment: number; ownership_stake: number; investment_date: string }
  returns: {
    irr:                  number
    roi_5_year:           number
    moic:                 number
    payback_period_years?: number
  }
  scenarios: {
    best_case:  { irr: number; roi: number }
    base_case:  { irr: number; roi: number }
    worst_case: { irr: number; roi: number }
  }
  risk_factors:       string[]
  revenue_forecast:   Record<string, number>
  valuation_forecast: Record<string, number>
  key_assumptions?:   string[]
  investment_thesis?: string
}

// ── Helpers ────────────────────────────────────────────────────────────────

const pct  = (n: number | undefined) => n != null ? `${(n * 100).toFixed(1)}%` : '—'
const fmtM = (n: number | undefined) => {
  if (n == null) return '—'
  if (n >= 1_000_000_000) return `$${(n / 1_000_000_000).toFixed(1)}B`
  return `$${(n / 1_000_000).toFixed(0)}M`
}
const fmtInput = (n: number) => {
  if (n >= 1_000_000_000) return `$${(n / 1_000_000_000).toFixed(1)}B`
  if (n >= 1_000_000)     return `$${(n / 1_000_000).toFixed(0)}M`
  return `$${n.toLocaleString()}`
}

/** IRR colour: ≥20% green, ≥10% blue, <10% red */
function irrColor(irr: number | undefined): string {
  if (irr == null) return 'text-ink-400'
  const p = irr * 100
  if (p >= 20) return 'text-pos-text'
  if (p >= 10) return 'text-accent-600'
  return 'text-neg-text'
}

/** ROI / MOIC colour: ≥2× green, ≥1× blue, <1× red */
function multipleColor(x: number | undefined): string {
  if (x == null) return 'text-ink-400'
  if (x >= 2) return 'text-pos-text'
  if (x >= 1) return 'text-accent-600'
  return 'text-neg-text'
}

/** Scenario row colour config */
const SCENARIO_CFG = [
  {
    key:   'best_case',
    label: 'Bull Case',
    bg:    'bg-pos-light',
    text:  'text-pos-text',
    bar:   'bg-pos',
  },
  {
    key:   'base_case',
    label: 'Base Case',
    bg:    'bg-accent-100',
    text:  'text-accent-600',
    bar:   'bg-accent-600',
  },
  {
    key:   'worst_case',
    label: 'Bear Case',
    bg:    'bg-neg-light',
    text:  'text-neg-text',
    bar:   'bg-neg',
  },
] as const

// ── Sub-components ─────────────────────────────────────────────────────────

/** KPI hero card shown in the Key Returns strip */
function ReturnKpi({
  label, value, sub, valueColor,
}: {
  label: string
  value: string
  sub:   string
  valueColor?: string
}) {
  return (
    <div className="bg-white border border-ink-200 rounded-lg px-5 py-4 flex flex-col gap-1 shadow-card">
      <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em]">{label}</p>
      <p className={`text-2xl font-semibold tabular-nums tracking-tight leading-none mt-0.5 ${valueColor ?? 'text-ink-900'}`}>
        {value}
      </p>
      <p className="text-xs text-ink-400 leading-none">{sub}</p>
    </div>
  )
}

/** Loading skeleton proportionate to result layout */
function ResultsSkeleton() {
  return (
    <div className="space-y-4 mt-2">
      {/* KPI strip */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        {[1, 2, 3, 4].map(i => <div key={i} className="skeleton h-[76px] rounded-lg" />)}
      </div>
      {/* Scenario table + risk 2-col */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="skeleton h-52 rounded-lg" />
        <div className="skeleton h-52 rounded-lg" />
      </div>
      {/* Forecast table */}
      <div className="skeleton h-44 rounded-lg" />
      {/* AI summary */}
      <div className="skeleton h-28 rounded-lg" />
    </div>
  )
}

// ── Main component ─────────────────────────────────────────────────────────

export default function ReturnPrediction() {
  const [league,     setLeague]     = useState<typeof LEAGUES[number]>('WNBA')
  const [investment, setInvestment] = useState('50000000')
  const [stake,      setStake]      = useState('0.15')
  const [date,       setDate]       = useState('2026-Q3')
  const [loading,    setLoading]    = useState(false)
  const [error,      setError]      = useState<string | null>(null)
  const [result,     setResult]     = useState<ReturnResult | null>(null)

  const investmentNum = parseFloat(investment) || 0
  const stakeNum      = parseFloat(stake)      || 0

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    try {
      setResult(await predictReturns({
        league,
        investment_scenario: {
          initial_investment: investmentNum,
          ownership_stake:    stakeNum,
          investment_date:    date,
        },
      }))
    } catch (err) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(msg || 'Prediction failed. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  // Sorted forecast years
  const forecastYears = result
    ? Object.keys(result.revenue_forecast ?? {}).sort()
    : []

  return (
    <div className="space-y-5">

      {/* ── PAGE HEADER ────────────────────────────────────────────────────── */}
      <div className="page-header">
        <h1>Return Prediction</h1>
        <p>AI-modelled IRR, ROI, and scenario analysis across bull, base, and bear cases for WNBA and NWSL investments.</p>
      </div>

      {/* ── INVESTMENT INPUTS ───────────────────────────────────────────────── */}
      <div className="card">
        <p className="text-sm font-semibold text-ink-700 mb-4">Investment Parameters</p>
        <form onSubmit={handleSubmit}>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">

            {/* League */}
            <div>
              <label className="input-label">League</label>
              <select
                value={league}
                onChange={e => setLeague(e.target.value as typeof LEAGUES[number])}
                className="input"
              >
                {LEAGUES.map(l => <option key={l} value={l}>{l}</option>)}
              </select>
            </div>

            {/* Investment amount */}
            <div>
              <label className="input-label">Investment ($)</label>
              <input
                type="number"
                value={investment}
                onChange={e => setInvestment(e.target.value)}
                min="1000000"
                className="input"
                placeholder="50000000"
              />
              {investmentNum > 0 && (
                <p className="text-xs text-ink-400 mt-1 tabular-nums">{fmtInput(investmentNum)}</p>
              )}
            </div>

            {/* Ownership stake */}
            <div>
              <label className="input-label">Ownership Stake</label>
              <input
                type="number"
                value={stake}
                onChange={e => setStake(e.target.value)}
                min="0.01" max="1" step="0.01"
                className="input"
                placeholder="0.15"
              />
              {stakeNum > 0 && (
                <p className="text-xs text-ink-400 mt-1 tabular-nums">{pct(stakeNum)} equity</p>
              )}
            </div>

            {/* Target date */}
            <div>
              <label className="input-label">Target Date</label>
              <input
                type="text"
                value={date}
                onChange={e => setDate(e.target.value)}
                placeholder="2026-Q3"
                className="input"
              />
            </div>
          </div>

          {/* Assumptions summary strip — shows what will be sent */}
          {investmentNum > 0 && stakeNum > 0 && (
            <div className="flex flex-wrap gap-4 mb-4 text-xs text-ink-500">
              <span><span className="font-medium text-ink-700">{league}</span> · {fmtInput(investmentNum)} initial investment</span>
              <span className="text-ink-300">·</span>
              <span><span className="font-medium text-ink-700">{pct(stakeNum)}</span> ownership stake</span>
              <span className="text-ink-300">·</span>
              <span>Entry <span className="font-medium text-ink-700">{date}</span></span>
              <span className="text-ink-300">·</span>
              <span>5-year horizon</span>
            </div>
          )}

          {/* Submit */}
          <button type="submit" disabled={loading} className="btn-primary">
            {loading ? (
              <><span className="spinner" /> Calculating…</>
            ) : (
              <>
                <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                  <path strokeLinecap="round" strokeLinejoin="round"
                    d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
                </svg>
                Run Prediction
              </>
            )}
          </button>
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
      {loading && <ResultsSkeleton />}

      {/* ── EMPTY STATE ─────────────────────────────────────────────────────── */}
      {!loading && !result && !error && (
        <div className="bg-white border border-ink-200 rounded-lg py-14 text-center shadow-card">
          <div className="w-10 h-10 rounded-md bg-ink-100 flex items-center justify-center mx-auto mb-3">
            <svg className="w-5 h-5 text-ink-300" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
              <path strokeLinecap="round" strokeLinejoin="round"
                d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
            </svg>
          </div>
          <p className="text-sm font-medium text-ink-600">No prediction generated yet</p>
          <p className="text-xs text-ink-400 mt-1">Enter investment parameters above and click Run Prediction.</p>
        </div>
      )}

      {/* ── RESULTS ─────────────────────────────────────────────────────────── */}
      {!loading && result && (
        <div className="space-y-4">

          {/* ── KEY RETURNS ─────────────────────────────────────────────────── */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
            <ReturnKpi
              label="IRR"
              value={pct(result.returns?.irr)}
              sub="Internal rate of return"
              valueColor={irrColor(result.returns?.irr)}
            />
            <ReturnKpi
              label="5-Year ROI"
              value={`${(result.returns?.roi_5_year ?? 0).toFixed(2)}×`}
              sub="Return on investment"
              valueColor={multipleColor(result.returns?.roi_5_year)}
            />
            <ReturnKpi
              label="MOIC"
              value={`${(result.returns?.moic ?? 0).toFixed(2)}×`}
              sub="Multiple on invested capital"
              valueColor={multipleColor(result.returns?.moic)}
            />
            <ReturnKpi
              label="Payback Period"
              value={
                result.returns?.payback_period_years
                  ? `${result.returns.payback_period_years}y`
                  : '—'
              }
              sub="Years to recoup investment"
            />
          </div>

          {/* ── SCENARIO TABLE + RISK FACTORS ───────────────────────────────── */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">

            {/* Scenario table */}
            <div className="bg-white border border-ink-200 rounded-lg overflow-hidden shadow-card">
              <div className="px-5 pt-4 pb-3 border-b border-ink-100">
                <h2 className="text-sm font-semibold text-ink-800">Scenario Analysis</h2>
                <p className="text-xs text-ink-400 mt-0.5">Bull / Base / Bear return projections</p>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-sm border-collapse">
                  <thead>
                    <tr className="border-b-2 border-ink-150">
                      <th className="text-left text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-5 py-2.5">Scenario</th>
                      <th className="text-right text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-4 py-2.5">IRR</th>
                      <th className="text-right text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-5 py-2.5">ROI</th>
                    </tr>
                  </thead>
                  <tbody>
                    {SCENARIO_CFG.map(({ key, label, bg, text }) => {
                      const d = result.scenarios?.[key as keyof typeof result.scenarios]
                      return (
                        <tr key={key} className="border-b border-ink-100 last:border-b-0">
                          <td className="px-5 py-3.5">
                            <span className={`text-xs font-semibold px-2 py-0.5 rounded ${bg} ${text}`}>
                              {label}
                            </span>
                          </td>
                          <td className={`px-4 py-3.5 text-right tabular-nums font-semibold text-sm ${text}`}>
                            {pct(d?.irr)}
                          </td>
                          <td className={`px-5 py-3.5 text-right tabular-nums font-semibold text-sm ${text}`}>
                            {pct(d?.roi)}
                          </td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>

              {/* Base case highlight row */}
              <div className="px-5 py-3 border-t border-ink-100 bg-ink-50 flex items-center justify-between">
                <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.06em]">Base Case Spread</p>
                <p className="text-xs text-ink-600 tabular-nums font-medium">
                  {pct(result.scenarios?.worst_case?.irr)} — {pct(result.scenarios?.best_case?.irr)} IRR
                </p>
              </div>

              <div className="px-5 py-2.5 border-t border-ink-100 bg-ink-50">
                <p className="text-2xs text-ink-400">
                  Source: AI scenario modelling · Juggernaut AI — GPT-4o
                </p>
              </div>
            </div>

            {/* Risk factors */}
            <div className="bg-white border border-ink-200 rounded-lg overflow-hidden shadow-card">
              <div className="px-5 pt-4 pb-3 border-b border-ink-100">
                <h2 className="text-sm font-semibold text-ink-800">Risk Factors</h2>
                <p className="text-xs text-ink-400 mt-0.5">Key investment risks to consider</p>
              </div>

              {result.risk_factors?.length > 0 ? (
                <ul className="divide-y divide-ink-100">
                  {result.risk_factors.map((risk, i) => (
                    <li key={i} className="flex items-start gap-3 px-5 py-3 hover:bg-ink-50 transition-colors">
                      <svg className="w-3.5 h-3.5 text-amber-500 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                        <path fillRule="evenodd"
                          d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
                          clipRule="evenodd" />
                      </svg>
                      <span className="text-sm text-ink-600 leading-snug">{risk}</span>
                    </li>
                  ))}
                </ul>
              ) : (
                <div className="px-5 py-8 text-center">
                  <p className="text-sm text-ink-400">No risk factors provided.</p>
                </div>
              )}

              <div className="px-5 py-2.5 border-t border-ink-100 bg-ink-50">
                <p className="text-2xs text-ink-400">
                  Source: AI risk assessment · Juggernaut AI — GPT-4o
                </p>
              </div>
            </div>
          </div>

          {/* ── 5-YEAR FORECAST TABLE ────────────────────────────────────────── */}
          {forecastYears.length > 0 && (
            <div className="bg-white border border-ink-200 rounded-lg overflow-hidden shadow-card">
              <div className="px-5 pt-4 pb-3 border-b border-ink-100">
                <h2 className="text-sm font-semibold text-ink-800">5-Year Financial Forecast</h2>
                <p className="text-xs text-ink-400 mt-0.5">Revenue and enterprise valuation projections</p>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-sm border-collapse">
                  <thead>
                    <tr className="border-b-2 border-ink-150">
                      <th className="text-left text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-5 py-2.5">Year</th>
                      <th className="text-right text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-4 py-2.5">Revenue</th>
                      <th className="text-right text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-4 py-2.5">YoY</th>
                      <th className="text-right text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-5 py-2.5">Valuation</th>
                    </tr>
                  </thead>
                  <tbody>
                    {forecastYears.map((yr, i) => {
                      const rev     = result.revenue_forecast[yr]
                      const val     = result.valuation_forecast?.[yr]
                      const prevRev = i > 0 ? result.revenue_forecast[forecastYears[i - 1]] : null
                      const yoy     = prevRev && prevRev > 0 ? (rev - prevRev) / prevRev : null
                      return (
                        <tr key={yr} className="border-b border-ink-100 last:border-b-0 hover:bg-ink-50 transition-colors">
                          <td className="px-5 py-3 font-medium text-ink-800">{yr}</td>
                          <td className="px-4 py-3 text-right tabular-nums text-ink-700 font-medium">
                            {fmtM(rev)}
                          </td>
                          <td className="px-4 py-3 text-right tabular-nums text-sm">
                            {yoy != null ? (
                              <span className={yoy >= 0 ? 'text-pos-text' : 'text-neg-text'}>
                                {yoy >= 0 ? '+' : ''}{(yoy * 100).toFixed(1)}%
                              </span>
                            ) : (
                              <span className="text-ink-400">—</span>
                            )}
                          </td>
                          <td className="px-5 py-3 text-right tabular-nums text-accent-600 font-medium">
                            {val != null ? fmtM(val) : '—'}
                          </td>
                        </tr>
                      )
                    })}
                  </tbody>
                </table>
              </div>

              <div className="px-5 py-2.5 border-t border-ink-100 bg-ink-50">
                <p className="text-2xs text-ink-400">
                  Source: AI revenue model · GPT-4o · Values in USD · YoY = year-over-year growth
                </p>
              </div>
            </div>
          )}

          {/* ── AI SUMMARY (thesis + assumptions) ───────────────────────────── */}
          {(result.investment_thesis || (result.key_assumptions?.length ?? 0) > 0) && (
            <div className="bg-white border border-ink-200 rounded-lg overflow-hidden shadow-card">
              <div className="px-5 pt-4 pb-3 border-b border-ink-100">
                <h2 className="text-sm font-semibold text-ink-800">AI Summary</h2>
                <p className="text-xs text-ink-400 mt-0.5">Investment thesis and key assumptions from the model</p>
              </div>

              <div className="px-5 py-4 space-y-4">

                {/* Thesis */}
                {result.investment_thesis && (
                  <div>
                    <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.06em] mb-2">
                      Investment Thesis
                    </p>
                    <div className="border-l-2 border-accent-500 pl-3">
                      <p className="text-sm text-ink-600 leading-relaxed">{result.investment_thesis}</p>
                    </div>
                  </div>
                )}

                {/* Key assumptions */}
                {(result.key_assumptions?.length ?? 0) > 0 && (
                  <div>
                    <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.06em] mb-2">
                      Key Assumptions
                    </p>
                    <ul className="space-y-1.5">
                      {result.key_assumptions!.map((a, i) => (
                        <li key={i} className="flex items-start gap-2 text-sm text-ink-600">
                          <span className="text-ink-300 flex-shrink-0 mt-0.5">—</span>
                          {a}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>

              <div className="px-5 py-2.5 border-t border-ink-100 bg-ink-50">
                <p className="text-2xs text-ink-400">
                  Source: Juggernaut AI — GPT-4o · {league} investment analysis · Assumptions are AI-generated, not financial advice
                </p>
              </div>
            </div>
          )}

        </div>
      )}

    </div>
  )
}

// Made with Bob
