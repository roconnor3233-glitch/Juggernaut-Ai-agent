import { useQuery } from '@tanstack/react-query'
import { getDashboardMetrics } from '../services/api'
import { Link } from 'react-router-dom'

// ── Types ──────────────────────────────────────────────────────────────────
interface MarketHealth     { wnba_score: number; nwsl_score: number; trend: 'up' | 'down' | 'stable' }
interface Opportunity      { league: string; opportunity_type: string; score: number; estimated_return: number }
interface InvestorPipeline { total_identified: number; high_priority: number; contacted: number; in_discussion: number }
interface Insight          { title: string; summary: string; date: string; priority: 'high' | 'medium' | 'low' }
interface DashboardMetrics {
  market_health:     MarketHealth
  top_opportunities: Opportunity[]
  investor_pipeline: InvestorPipeline
  recent_insights:   Insight[]
}

// ── Helpers ────────────────────────────────────────────────────────────────

/** Color-code a 0–10 investment score */
function scoreColor(score: number): string {
  if (score >= 7)  return 'text-pos-text'
  if (score >= 5)  return 'text-accent-600'
  return 'text-neg-text'
}
function scoreBg(score: number): string {
  if (score >= 7)  return 'bg-pos-light text-pos-text'
  if (score >= 5)  return 'bg-accent-100 text-accent-600'
  return 'bg-neg-light text-neg-text'
}

/** Color-code an IRR value (decimal, e.g. 0.22 = 22%) */
function irrBg(irr: number): string {
  const pct = irr * 100
  if (pct >= 20) return 'bg-pos-light text-pos-text'
  if (pct >= 10) return 'bg-accent-100 text-accent-600'
  return 'bg-neg-light text-neg-text'
}

/** Format a decimal IRR as a % string */
function fmtIrr(irr: number): string {
  return `${(irr * 100).toFixed(1)}%`
}

/** Trend arrow + label */
const TREND_MAP: Record<string, { label: string; cls: string }> = {
  up:     { label: '↑ Improving', cls: 'text-pos-text' },
  down:   { label: '↓ Declining',  cls: 'text-neg-text' },
  stable: { label: '→ Stable',    cls: 'text-ink-500'   },
}

/** Priority display config */
const PRIORITY_CFG: Record<string, { dot: string; badge: string; label: string }> = {
  high:   { dot: 'bg-neg',       badge: 'bg-neg-light text-neg-text',         label: 'High'   },
  medium: { dot: 'bg-amber-400', badge: 'bg-amber-100 text-amber-700',        label: 'Medium' },
  low:    { dot: 'bg-accent-500',badge: 'bg-accent-100 text-accent-600',      label: 'Low'    },
}

// ── Sub-components ─────────────────────────────────────────────────────────

function KpiCard({
  label, value, unit, sub, color,
}: {
  label: string
  value: string | number
  unit?: string
  sub?: string
  color?: string
}) {
  return (
    <div className="bg-white border border-ink-200 rounded-lg px-5 py-4 flex flex-col gap-1"
         style={{ boxShadow: '0 1px 3px 0 rgb(0 0 0 / .05), 0 0 0 1px rgb(0 0 0 / .03)' }}>
      <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em]">{label}</p>
      <div className="flex items-baseline gap-1 mt-0.5">
        <span className={`text-2xl font-semibold tracking-tight tabular-nums leading-none ${color ?? 'text-ink-900'}`}>
          {value}
        </span>
        {unit && <span className="text-xs text-ink-400">{unit}</span>}
      </div>
      {sub && <p className="text-xs text-ink-400 leading-none">{sub}</p>}
    </div>
  )
}

/** Thin horizontal pipeline progress bar */
function PipelineBar({ total, high, contacted, discussing }: {
  total: number; high: number; contacted: number; discussing: number
}) {
  if (!total) return null
  const stages = [
    { label: 'Identified',    value: total,      color: 'bg-ink-300' },
    { label: 'High Priority', value: high,        color: 'bg-accent-500' },
    { label: 'Contacted',     value: contacted,   color: 'bg-amber-400' },
    { label: 'In Discussion', value: discussing,  color: 'bg-pos' },
  ]
  return (
    <div className="mt-4 pt-4 border-t border-ink-100">
      <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] mb-3">
        Pipeline Stages
      </p>
      <div className="space-y-2.5">
        {stages.map(({ label, value, color }) => (
          <div key={label} className="flex items-center gap-3">
            <span className="text-xs text-ink-500 w-28 flex-shrink-0">{label}</span>
            <div className="flex-1 h-1.5 bg-ink-100 rounded-full overflow-hidden">
              <div
                className={`h-full ${color} rounded-full`}
                style={{ width: total > 0 ? `${Math.min(100, (value / total) * 100)}%` : '0%' }}
              />
            </div>
            <span className="text-xs font-medium text-ink-700 tabular-nums w-5 text-right">{value}</span>
          </div>
        ))}
      </div>
    </div>
  )
}

// ── Loading skeleton ───────────────────────────────────────────────────────
function LoadingSkeleton() {
  return (
    <div className="space-y-5">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="space-y-2">
          <div className="skeleton h-5 w-40" />
          <div className="skeleton h-3 w-56" />
        </div>
        <div className="skeleton h-6 w-16 rounded" />
      </div>
      {/* KPI row */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        {[1,2,3,4].map(i => <div key={i} className="skeleton h-[76px] rounded-lg" />)}
      </div>
      {/* Body */}
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-4">
        <div className="lg:col-span-3 skeleton h-64 rounded-lg" />
        <div className="lg:col-span-2 skeleton h-64 rounded-lg" />
      </div>
      {/* Insights */}
      <div className="skeleton h-40 rounded-lg" />
    </div>
  )
}

// ── Empty state ────────────────────────────────────────────────────────────
function EmptyOpportunities() {
  return (
    <div className="py-12 text-center">
      <div className="w-10 h-10 rounded-md bg-ink-100 flex items-center justify-center mx-auto mb-3">
        <svg className="w-5 h-5 text-ink-300" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
          <path strokeLinecap="round" strokeLinejoin="round"
            d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
        </svg>
      </div>
      <p className="text-ink-500 text-sm font-medium mb-1">No opportunities yet</p>
      <p className="text-ink-400 text-xs mb-4">Run a market analysis to generate investment opportunities.</p>
      <Link to="/market-analysis" className="btn-primary text-xs">
        Run Market Analysis
      </Link>
    </div>
  )
}

// ── Main component ─────────────────────────────────────────────────────────
export default function Dashboard() {
  const { data: metrics, isLoading, error, refetch, dataUpdatedAt } = useQuery<DashboardMetrics>({
    queryKey: ['dashboard-metrics'],
    queryFn:  getDashboardMetrics,
  })

  if (isLoading) return <LoadingSkeleton />

  if (error) {
    return (
      <div className="min-h-[300px] flex flex-col items-center justify-center text-center">
        <div className="w-10 h-10 rounded-md bg-neg-light flex items-center justify-center mb-3">
          <svg className="w-5 h-5 text-neg" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
            <path strokeLinecap="round" strokeLinejoin="round"
              d="M12 9v3.75m9-.75a9 9 0 11-18 0 9 9 0 0118 0zm-9 3.75h.008v.008H12v-.008z" />
          </svg>
        </div>
        <p className="text-ink-700 text-sm font-medium mb-1">Unable to load dashboard</p>
        <p className="text-ink-400 text-xs mb-4">The API may be unavailable. Check your connection and try again.</p>
        <button onClick={() => refetch()} className="btn-secondary text-xs">
          Retry
        </button>
      </div>
    )
  }

  const trend = metrics?.market_health?.trend ?? 'stable'
  const pip   = metrics?.investor_pipeline
  const trendCfg = TREND_MAP[trend]
  const updatedAt = dataUpdatedAt ? new Date(dataUpdatedAt).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : null

  const wnbaScore = metrics?.market_health?.wnba_score ?? 0
  const nwslScore = metrics?.market_health?.nwsl_score ?? 0

  return (
    <div className="space-y-5">

      {/* ── HEADER ─────────────────────────────────────────────────────────── */}
      <div className="flex items-start justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold text-ink-900 tracking-tight">Dashboard</h1>
          <p className="text-sm text-ink-500 mt-0.5">WNBA &amp; NWSL investment intelligence</p>
        </div>
        <div className="flex items-center gap-3 flex-shrink-0">
          {updatedAt && (
            <span className="text-xs text-ink-400">Updated {updatedAt}</span>
          )}
          <button
            onClick={() => refetch()}
            className="btn-secondary text-xs flex items-center gap-1.5"
          >
            <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round"
                d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
            </svg>
            Refresh
          </button>
        </div>
      </div>

      {/* ── KPI STRIP ──────────────────────────────────────────────────────── */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">

        <KpiCard
          label="WNBA Market Score"
          value={wnbaScore.toFixed(1)}
          unit="/10"
          sub={trendCfg.label}
          color={scoreColor(wnbaScore)}
        />

        <KpiCard
          label="NWSL Market Score"
          value={nwslScore.toFixed(1)}
          unit="/10"
          sub="Women's Soccer League"
          color={scoreColor(nwslScore)}
        />

        <KpiCard
          label="Investors Identified"
          value={pip?.total_identified ?? 0}
          sub={`${pip?.high_priority ?? 0} high priority`}
        />

        <KpiCard
          label="In Discussion"
          value={pip?.in_discussion ?? 0}
          sub={`${pip?.contacted ?? 0} contacted`}
        />
      </div>

      {/* ── INVESTMENT DATA ─────────────────────────────────────────────────── */}
      <div className="grid grid-cols-1 lg:grid-cols-5 gap-4">

        {/* Opportunities table — 3 cols */}
        <div className="lg:col-span-3 bg-white border border-ink-200 rounded-lg overflow-hidden"
             style={{ boxShadow: '0 1px 3px 0 rgb(0 0 0 / .05), 0 0 0 1px rgb(0 0 0 / .03)' }}>
          {/* Card header */}
          <div className="px-5 pt-4 pb-3 border-b border-ink-100 flex items-center justify-between">
            <div>
              <h2 className="text-sm font-semibold text-ink-800">Top Opportunities</h2>
              <p className="text-xs text-ink-400 mt-0.5">Ranked by estimated IRR</p>
            </div>
            <Link to="/market-analysis"
              className="text-xs text-accent-600 hover:text-accent-700 font-medium flex items-center gap-1">
              Run analysis
              <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7" />
              </svg>
            </Link>
          </div>

          {/* Table or empty */}
          {metrics?.top_opportunities?.length ? (
            <div className="overflow-x-auto">
              <table className="w-full text-sm border-collapse">
                <thead>
                  <tr className="border-b border-ink-100">
                    <th className="text-left text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-5 py-2.5">League</th>
                    <th className="text-left text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-3 py-2.5">Opportunity</th>
                    <th className="text-center text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-3 py-2.5">Score</th>
                    <th className="text-right text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] px-5 py-2.5">Est. IRR</th>
                  </tr>
                </thead>
                <tbody>
                  {metrics.top_opportunities.map((opp, i) => (
                    <tr key={i} className="border-b border-ink-100 last:border-b-0 hover:bg-ink-50 transition-colors">
                      <td className="px-5 py-3">
                        <span className="inline-block border border-ink-200 text-ink-600 bg-white text-xs font-medium px-2 py-0.5 rounded">
                          {opp.league}
                        </span>
                      </td>
                      <td className="px-3 py-3 font-medium text-ink-800">{opp.opportunity_type}</td>
                      <td className="px-3 py-3 text-center">
                        <span className={`inline-block text-xs font-semibold px-2 py-0.5 rounded tabular-nums ${scoreBg(opp.score)}`}>
                          {opp.score?.toFixed(1)}
                        </span>
                      </td>
                      <td className="px-5 py-3 text-right">
                        <span className={`inline-block text-xs font-semibold px-2 py-0.5 rounded tabular-nums ${irrBg(opp.estimated_return)}`}>
                          {fmtIrr(opp.estimated_return)}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <EmptyOpportunities />
          )}

          {/* Source footer */}
          <div className="px-5 py-2.5 border-t border-ink-100 bg-ink-50">
            <p className="text-2xs text-ink-400">
              Source: AI-generated from market analysis · Score: 0–10 · IRR: estimated 5-year internal rate of return
            </p>
          </div>
        </div>

        {/* Investor Pipeline — 2 cols */}
        <div className="lg:col-span-2 bg-white border border-ink-200 rounded-lg"
             style={{ boxShadow: '0 1px 3px 0 rgb(0 0 0 / .05), 0 0 0 1px rgb(0 0 0 / .03)' }}>
          {/* Card header */}
          <div className="px-5 pt-4 pb-3 border-b border-ink-100 flex items-center justify-between">
            <div>
              <h2 className="text-sm font-semibold text-ink-800">Investor Pipeline</h2>
              <p className="text-xs text-ink-400 mt-0.5">Active prospects by stage</p>
            </div>
            <Link to="/investor-discovery"
              className="text-xs text-accent-600 hover:text-accent-700 font-medium flex items-center gap-1">
              Discover
              <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7" />
              </svg>
            </Link>
          </div>

          <div className="px-5 py-4">
            {/* 2×2 mini KPI grid */}
            <div className="grid grid-cols-2 gap-3">
              {[
                { label: 'Identified',    value: pip?.total_identified ?? 0, color: 'text-ink-900' },
                { label: 'High Priority', value: pip?.high_priority    ?? 0, color: 'text-accent-600' },
                { label: 'Contacted',     value: pip?.contacted        ?? 0, color: 'text-amber-600' },
                { label: 'In Discussion', value: pip?.in_discussion    ?? 0, color: 'text-pos-text' },
              ].map(({ label, value, color }) => (
                <div key={label} className="bg-ink-50 rounded-md px-3.5 py-3 border border-ink-100">
                  <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.07em] mb-1">{label}</p>
                  <p className={`text-xl font-semibold tracking-tight tabular-nums leading-none ${color}`}>{value}</p>
                </div>
              ))}
            </div>

            {/* Pipeline progress bars */}
            <PipelineBar
              total={pip?.total_identified ?? 0}
              high={pip?.high_priority ?? 0}
              contacted={pip?.contacted ?? 0}
              discussing={pip?.in_discussion ?? 0}
            />
          </div>

          {/* Source footer */}
          <div className="px-5 py-2.5 border-t border-ink-100 bg-ink-50 rounded-b-lg">
            <p className="text-2xs text-ink-400">
              Source: Investor database · Scores powered by AI fit analysis
            </p>
          </div>
        </div>
      </div>

      {/* ── AI INSIGHTS ────────────────────────────────────────────────────── */}
      <div className="bg-white border border-ink-200 rounded-lg overflow-hidden"
           style={{ boxShadow: '0 1px 3px 0 rgb(0 0 0 / .05), 0 0 0 1px rgb(0 0 0 / .03)' }}>
        {/* Card header */}
        <div className="px-5 pt-4 pb-3 border-b border-ink-100 flex items-center justify-between">
          <div>
            <h2 className="text-sm font-semibold text-ink-800">AI Insights</h2>
            <p className="text-xs text-ink-400 mt-0.5">Generated from recent market analyses</p>
          </div>
          {!!metrics?.recent_insights?.length && (
            <span className="bg-ink-100 text-ink-500 text-xs font-medium px-2 py-0.5 rounded tabular-nums">
              {metrics.recent_insights.length}
            </span>
          )}
        </div>

        {metrics?.recent_insights?.length ? (
          <div>
            {metrics.recent_insights.map((ins, i) => {
              const cfg = PRIORITY_CFG[ins.priority] ?? PRIORITY_CFG.low
              return (
                <div key={i}
                  className="px-5 py-3.5 border-b border-ink-100 last:border-b-0 flex items-start gap-4 hover:bg-ink-50 transition-colors">
                  {/* Priority dot */}
                  <div className={`w-1.5 h-1.5 rounded-full flex-shrink-0 mt-1.5 ${cfg.dot}`} />
                  {/* Content */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-start justify-between gap-3 flex-wrap">
                      <p className="text-sm font-medium text-ink-800 leading-snug">{ins.title}</p>
                      <span className={`text-2xs font-semibold px-1.5 py-0.5 rounded uppercase tracking-[0.06em] flex-shrink-0 ${cfg.badge}`}>
                        {cfg.label}
                      </span>
                    </div>
                    <p className="text-xs text-ink-500 mt-1 leading-relaxed">{ins.summary}</p>
                  </div>
                  {/* Date */}
                  <time className="text-xs text-ink-300 flex-shrink-0 mt-0.5 tabular-nums">
                    {new Date(ins.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
                  </time>
                </div>
              )
            })}
          </div>
        ) : (
          <div className="py-10 text-center px-6">
            <p className="text-ink-500 text-sm font-medium mb-1">No insights yet</p>
            <p className="text-ink-400 text-xs">
              Run a market analysis to generate AI-powered investment insights.
            </p>
          </div>
        )}

        {/* Source footer */}
        <div className="px-5 py-2.5 border-t border-ink-100 bg-ink-50">
          <p className="text-2xs text-ink-400">
            Source: AI-generated · GPT-4o analysis of WNBA &amp; NWSL market data · Juggernaut Capital Partners
          </p>
        </div>
      </div>

    </div>
  )
}

// Made with Bob
