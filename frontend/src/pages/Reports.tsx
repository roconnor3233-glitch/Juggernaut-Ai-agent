import { useState } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { generateReport, listReports } from '../services/api'

// ── Types ──────────────────────────────────────────────────────────────────

interface ReportItem {
  report_id: number
  report_type: string
  title: string
  executive_summary: string
  created_at: string
  download_url?: string
}

interface ReportsListResponse {
  total: number
  reports: ReportItem[]
}

const REPORT_TYPES = [
  {
    value: 'market',
    label: 'Market Analysis',
    desc: 'Current WNBA / NWSL viewership, attendance, and sponsorship overview',
  },
  {
    value: 'investment',
    label: 'Investment Analysis',
    desc: 'Return projections, scenario modelling, and risk factors',
  },
  {
    value: 'investor',
    label: 'Investor Pipeline',
    desc: 'Ranked investor profiles and outreach readiness summary',
  },
  {
    value: 'comprehensive',
    label: 'Comprehensive Report',
    desc: 'Full market + returns + investor pipeline in one document',
  },
]

const TYPE_BADGE: Record<string, string> = {
  market:        'badge-blue',
  investment:    'badge-green',
  investor:      'badge-slate',
  comprehensive: 'badge-yellow',
}

const TYPE_LABEL: Record<string, string> = {
  market:        'Market',
  investment:    'Investment',
  investor:      'Investor',
  comprehensive: 'Comprehensive',
}

// ── Helpers ────────────────────────────────────────────────────────────────

function fmtDate(iso: string) {
  return new Date(iso).toLocaleDateString('en-US', {
    month: 'short', day: 'numeric', year: 'numeric',
  })
}

// ── Main component ─────────────────────────────────────────────────────────

export default function Reports() {
  const queryClient = useQueryClient()

  const [reportType, setReportType] = useState('comprehensive')
  const [title, setTitle]           = useState('')
  const [selected, setSelected]     = useState<ReportItem | null>(null)

  const { data: reportsData, isLoading: loadingReports } = useQuery<ReportsListResponse>({
    queryKey: ['reports-list'],
    queryFn: () => listReports({ limit: 20 }),
  })

  const reports: ReportItem[] = reportsData?.reports ?? []

  const {
    mutate: generate,
    isPending,
    error,
  } = useMutation({
    mutationFn: () =>
      generateReport({
        report_type: reportType,
        title: title.trim() || `${TYPE_LABEL[reportType] ?? 'Report'} — ${new Date().toLocaleDateString('en-US', { month: 'short', year: 'numeric' })}`,
      }),
    onSuccess: (data: ReportItem) => {
      setSelected(data)
      queryClient.invalidateQueries({ queryKey: ['reports-list'] })
    },
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    setSelected(null)
    generate()
  }

  const errMsg = (error as { response?: { data?: { detail?: string } } } | null)
    ?.response?.data?.detail ?? 'Report generation failed. Please try again.'

  return (
    <div className="space-y-5">

      {/* ── HEADER ─────────────────────────────────────────────────────────── */}
      <div className="page-header">
        <h1>Reports</h1>
        <p>Generate and review institutional-grade investment reports for WNBA &amp; NWSL.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-5 gap-5">

        {/* ── LEFT: GENERATE + HISTORY ───────────────────────────────────── */}
        <div className="lg:col-span-2 space-y-4">

          {/* Generator form */}
          <form onSubmit={handleSubmit} className="card space-y-4">
            <div>
              <p className="section-title mb-3">Generate Report</p>

              <label className="input-label mb-2 block">Report Type</label>
              <div className="space-y-1.5">
                {REPORT_TYPES.map(t => (
                  <label
                    key={t.value}
                    className={`flex items-start gap-3 px-3 py-2.5 rounded border cursor-pointer transition-colors duration-100 ${
                      reportType === t.value
                        ? 'border-accent-400 bg-accent-50'
                        : 'border-ink-200 bg-white hover:border-ink-300 hover:bg-ink-50'
                    }`}
                  >
                    <input
                      type="radio"
                      name="report_type"
                      value={t.value}
                      checked={reportType === t.value}
                      onChange={() => setReportType(t.value)}
                      className="mt-0.5 w-3.5 h-3.5 text-accent-600 border-ink-300 focus:ring-accent-500"
                    />
                    <div>
                      <p className={`text-sm font-medium leading-none ${reportType === t.value ? 'text-accent-700' : 'text-ink-800'}`}>
                        {t.label}
                      </p>
                      <p className="text-xs text-ink-400 mt-1">{t.desc}</p>
                    </div>
                  </label>
                ))}
              </div>
            </div>

            <div>
              <label className="input-label mb-1.5 block">
                Report Title <span className="text-ink-400 font-normal normal-case">(optional)</span>
              </label>
              <input
                type="text"
                value={title}
                onChange={e => setTitle(e.target.value)}
                placeholder={`${TYPE_LABEL[reportType] ?? 'Report'} — ${new Date().toLocaleDateString('en-US', { month: 'short', year: 'numeric' })}`}
                className="input"
              />
            </div>

            <button
              type="submit"
              disabled={isPending}
              className="btn-primary w-full flex items-center justify-center gap-2"
            >
              {isPending ? (
                <>
                  <span className="spinner" />
                  Generating…
                </>
              ) : (
                <>
                  <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                    <path strokeLinecap="round" strokeLinejoin="round"
                      d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                  Generate Report
                </>
              )}
            </button>

            {error && (
              <div className="alert-error text-xs">
                <svg className="w-3.5 h-3.5 flex-shrink-0 mt-px" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd"
                    d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                    clipRule="evenodd" />
                </svg>
                {errMsg}
              </div>
            )}
          </form>

          {/* Report history */}
          <div className="card p-0 overflow-hidden">
            <div className="px-4 pt-3.5 pb-3 border-b border-ink-100 flex items-center justify-between">
              <p className="section-title">Recent Reports</p>
              {!!reportsData?.total && (
                <span className="bg-ink-100 text-ink-500 text-xs font-medium px-2 py-0.5 rounded tabular-nums">
                  {reportsData.total}
                </span>
              )}
            </div>

            {loadingReports ? (
              <div className="p-4 space-y-2">
                {[1, 2, 3].map(i => <div key={i} className="skeleton h-12 rounded" />)}
              </div>
            ) : reports.length === 0 ? (
              <div className="py-10 text-center px-4">
                <p className="text-sm text-ink-500 font-medium">No reports yet</p>
                <p className="text-xs text-ink-400 mt-1">Generate your first report above.</p>
              </div>
            ) : (
              <div className="divide-y divide-ink-100">
                {reports.map(r => {
                  const active = selected?.report_id === r.report_id
                  return (
                    <button
                      key={r.report_id}
                      type="button"
                      onClick={() => setSelected(r)}
                      className={`w-full text-left px-4 py-3 flex items-start gap-3 transition-colors hover:bg-ink-50 ${
                        active ? 'bg-accent-50' : ''
                      }`}
                    >
                      <div className="flex-1 min-w-0">
                        <p className={`text-sm font-medium leading-snug truncate ${active ? 'text-accent-700' : 'text-ink-800'}`}>
                          {r.title}
                        </p>
                        <div className="flex items-center gap-2 mt-1">
                          <span className={`badge text-xs ${TYPE_BADGE[r.report_type] ?? 'badge-slate'}`}>
                            {TYPE_LABEL[r.report_type] ?? r.report_type}
                          </span>
                          <span className="text-xs text-ink-400 tabular-nums">{fmtDate(r.created_at)}</span>
                        </div>
                      </div>
                    </button>
                  )
                })}
              </div>
            )}
          </div>
        </div>

        {/* ── RIGHT: REPORT VIEW ─────────────────────────────────────────── */}
        <div className="lg:col-span-3">
          {selected ? (
            <div className="card-elevated space-y-5">

              {/* Report header */}
              <div className="flex items-start justify-between gap-4 flex-wrap">
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1.5 flex-wrap">
                    <span className={`badge ${TYPE_BADGE[selected.report_type] ?? 'badge-slate'}`}>
                      {TYPE_LABEL[selected.report_type] ?? selected.report_type}
                    </span>
                    <span className="text-xs text-ink-400 tabular-nums">Report #{selected.report_id}</span>
                    <span className="text-xs text-ink-400">{fmtDate(selected.created_at)}</span>
                  </div>
                  <h2 className="text-base font-semibold text-ink-900 tracking-tight leading-snug">
                    {selected.title}
                  </h2>
                </div>
              </div>

              <div className="divider" />

              {/* Executive summary */}
              <div>
                <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.06em] mb-3">
                  Executive Summary
                </p>
                <div className="border-l-2 border-accent-500 pl-4">
                  <p className="text-sm text-ink-700 leading-relaxed whitespace-pre-wrap">
                    {selected.executive_summary}
                  </p>
                </div>
              </div>

              {/* What's included */}
              <div className="bg-ink-50 border border-ink-100 rounded-md px-4 py-3.5">
                <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.06em] mb-2.5">
                  Report Contents
                </p>
                <ul className="space-y-1.5">
                  {(() => {
                    const type = selected.report_type
                    const items: string[] = []
                    if (type === 'market' || type === 'comprehensive') {
                      items.push('Viewership & attendance trends (WNBA / NWSL)')
                      items.push('Sponsorship revenue and major brand partners')
                      items.push('Media rights valuation and deal timeline')
                      items.push('Sentiment analysis and trending topics')
                    }
                    if (type === 'investment' || type === 'comprehensive') {
                      items.push('Bull / base / bear scenario return projections')
                      items.push('IRR and 5-year ROI modelling')
                      items.push('Key risk factors and mitigants')
                    }
                    if (type === 'investor' || type === 'comprehensive') {
                      items.push('AI-scored investor profiles and fit analysis')
                      items.push('Pipeline stage breakdown by investor')
                      items.push('Recommended outreach approach per investor')
                    }
                    return items.map((item, i) => (
                      <li key={i} className="flex items-start gap-2 text-xs text-ink-600">
                        <svg className="w-3.5 h-3.5 text-pos flex-shrink-0 mt-px" fill="currentColor" viewBox="0 0 20 20">
                          <path fillRule="evenodd"
                            d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                            clipRule="evenodd" />
                        </svg>
                        {item}
                      </li>
                    ))
                  })()}
                </ul>
              </div>

              {/* Source footer */}
              <div className="border-t border-ink-100 pt-4">
                <p className="text-2xs text-ink-400">
                  Generated by Juggernaut AI · GPT-4o ·{' '}
                  {REPORT_TYPES.find(t => t.value === selected.report_type)?.label ?? selected.report_type} Report ·{' '}
                  {fmtDate(selected.created_at)}
                </p>
              </div>
            </div>
          ) : (
            <div className="card-elevated min-h-[400px] flex flex-col items-center justify-center text-center">
              {isPending ? (
                <>
                  <div className="w-10 h-10 rounded-md bg-accent-50 flex items-center justify-center mb-3">
                    <svg className="w-5 h-5 text-accent-400 animate-spin" fill="none" viewBox="0 0 24 24">
                      <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
                      <path className="opacity-75" fill="currentColor"
                        d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
                    </svg>
                  </div>
                  <p className="text-ink-600 text-sm font-medium">Building report…</p>
                  <p className="text-ink-400 text-xs mt-1">Compiling market data and AI analysis.</p>
                </>
              ) : (
                <>
                  <div className="w-10 h-10 rounded-md bg-ink-100 flex items-center justify-center mb-3">
                    <svg className="w-5 h-5 text-ink-300" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                      <path strokeLinecap="round" strokeLinejoin="round"
                        d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                    </svg>
                  </div>
                  <p className="text-ink-600 text-sm font-medium">No report selected</p>
                  <p className="text-ink-400 text-xs mt-1">
                    Generate a new report or select one from history.
                  </p>
                </>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

// Made with Bob
