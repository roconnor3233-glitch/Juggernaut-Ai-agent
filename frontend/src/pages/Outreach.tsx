import { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { listInvestors, generateOutreach } from '../services/api'

// ── Types ──────────────────────────────────────────────────────────────────

interface InvestorItem {
  investor_id: string
  name: string
  type: string
  score: number
}

interface OutreachResult {
  material_id: number
  investor_id: string
  material_type: string
  subject_line: string | null
  content: string
  created_at: string
}

const MATERIAL_TYPES = [
  { value: 'email',             label: 'Introductory Email',    desc: 'Personalised first-touch cold outreach' },
  { value: 'pitch_deck',        label: 'Pitch Deck Brief',      desc: 'Slide-by-slide talking points & narrative' },
  { value: 'executive_summary', label: 'Executive Summary',     desc: 'One-page investment overview for principals' },
  { value: 'meeting_brief',     label: 'Meeting Brief',         desc: 'Pre-meeting prep sheet with key talking points' },
]

// ── Helpers ────────────────────────────────────────────────────────────────

function scoreBg(score: number) {
  if (score >= 90) return 'bg-pos-light text-pos-text'
  if (score >= 75) return 'bg-accent-100 text-accent-600'
  return 'bg-amber-100 text-amber-700'
}

/** Try to parse structured JSON content from the raw content string */
function parseContent(raw: string): Record<string, unknown> | null {
  try {
    const parsed = JSON.parse(raw)
    if (typeof parsed === 'object' && parsed !== null) return parsed as Record<string, unknown>
  } catch {
    // not JSON — treat as plain text
  }
  return null
}

// ── Content renderer ───────────────────────────────────────────────────────

function ContentBlock({ result }: { result: OutreachResult }) {
  const structured = parseContent(result.content)

  if (structured) {
    // Render each key/value pair as a labelled section
    return (
      <div className="space-y-4">
        {Object.entries(structured).map(([key, val]) => {
          const label = key.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())
          if (Array.isArray(val)) {
            return (
              <div key={key}>
                <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.06em] mb-1.5">{label}</p>
                <ul className="space-y-1">
                  {(val as unknown[]).map((item, i) => (
                    <li key={i} className="flex items-start gap-2 text-sm text-ink-700 leading-relaxed">
                      <span className="text-ink-300 mt-0.5 flex-shrink-0">—</span>
                      <span>{String(item)}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )
          }
          return (
            <div key={key}>
              <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.06em] mb-1.5">{label}</p>
              <p className="text-sm text-ink-700 leading-relaxed whitespace-pre-wrap">{String(val)}</p>
            </div>
          )
        })}
      </div>
    )
  }

  // Plain text fallback
  return (
    <p className="text-sm text-ink-700 leading-relaxed whitespace-pre-wrap">{result.content}</p>
  )
}

// ── Main component ─────────────────────────────────────────────────────────

export default function Outreach() {
  const [selectedInvestor, setSelectedInvestor] = useState<InvestorItem | null>(null)
  const [materialType, setMaterialType]         = useState('email')
  const [customNotes, setCustomNotes]            = useState('')
  const [result, setResult]                      = useState<OutreachResult | null>(null)
  const [copied, setCopied]                      = useState(false)

  const { data: investorsData, isLoading: loadingInvestors } = useQuery({
    queryKey: ['investors-list'],
    queryFn: () => listInvestors({ limit: 50 }),
  })

  const investors: InvestorItem[] = investorsData?.investors ?? []

  const { mutate: generate, isPending, error } = useMutation({
    mutationFn: () =>
      generateOutreach({
        investor_id:   selectedInvestor!.investor_id,
        material_type: materialType,
        custom_notes:  customNotes || undefined,
      }),
    onSuccess: (data: OutreachResult) => {
      setResult(data)
      setCopied(false)
    },
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!selectedInvestor) return
    setResult(null)
    generate()
  }

  const handleCopy = () => {
    if (!result) return
    navigator.clipboard.writeText(result.content).then(() => {
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    })
  }

  const errMsg = (error as { response?: { data?: { detail?: string } } } | null)
    ?.response?.data?.detail ?? 'Generation failed. Please try again.'

  const selectedTypeCfg = MATERIAL_TYPES.find(t => t.value === materialType)

  return (
    <div className="space-y-5">

      {/* ── HEADER ─────────────────────────────────────────────────────────── */}
      <div className="page-header">
        <h1>Outreach Generator</h1>
        <p>AI-generated personalised materials for WNBA &amp; NWSL investor outreach.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-5 gap-5">

        {/* ── LEFT: FORM ─────────────────────────────────────────────────── */}
        <div className="lg:col-span-2 space-y-4">

          <form onSubmit={handleSubmit} className="space-y-4">

            {/* Investor selector */}
            <div className="card">
              <label className="input-label mb-2 block">Target Investor</label>

              {loadingInvestors ? (
                <div className="space-y-2">
                  {[1, 2, 3].map(i => <div key={i} className="skeleton h-14 rounded" />)}
                </div>
              ) : (
                <div className="space-y-1.5 max-h-64 overflow-y-auto pr-1">
                  {investors.map(inv => {
                    const active = selectedInvestor?.investor_id === inv.investor_id
                    return (
                      <button
                        key={inv.investor_id}
                        type="button"
                        onClick={() => setSelectedInvestor(inv)}
                        className={`w-full flex items-center justify-between px-3 py-2.5 rounded border text-left transition-colors duration-100 ${
                          active
                            ? 'border-accent-400 bg-accent-50'
                            : 'border-ink-200 bg-white hover:border-ink-300 hover:bg-ink-50'
                        }`}
                      >
                        <div>
                          <p className={`text-sm font-medium leading-none ${active ? 'text-accent-700' : 'text-ink-800'}`}>
                            {inv.name}
                          </p>
                          <p className="text-xs text-ink-400 mt-1">{inv.type}</p>
                        </div>
                        <span className={`badge text-xs tabular-nums flex-shrink-0 ml-2 ${scoreBg(inv.score)}`}>
                          {inv.score?.toFixed(0)}
                        </span>
                      </button>
                    )
                  })}
                  {investors.length === 0 && (
                    <p className="text-sm text-ink-400 text-center py-6">
                      No investors found. Run Investor Discovery first.
                    </p>
                  )}
                </div>
              )}
            </div>

            {/* Material type */}
            <div className="card">
              <label className="input-label mb-2 block">Material Type</label>
              <div className="space-y-1.5">
                {MATERIAL_TYPES.map(t => (
                  <label
                    key={t.value}
                    className={`flex items-start gap-3 px-3 py-2.5 rounded border cursor-pointer transition-colors duration-100 ${
                      materialType === t.value
                        ? 'border-accent-400 bg-accent-50'
                        : 'border-ink-200 bg-white hover:border-ink-300 hover:bg-ink-50'
                    }`}
                  >
                    <input
                      type="radio"
                      name="material_type"
                      value={t.value}
                      checked={materialType === t.value}
                      onChange={() => setMaterialType(t.value)}
                      className="mt-0.5 w-3.5 h-3.5 text-accent-600 border-ink-300 focus:ring-accent-500"
                    />
                    <div>
                      <p className={`text-sm font-medium leading-none ${materialType === t.value ? 'text-accent-700' : 'text-ink-800'}`}>
                        {t.label}
                      </p>
                      <p className="text-xs text-ink-400 mt-1">{t.desc}</p>
                    </div>
                  </label>
                ))}
              </div>
            </div>

            {/* Custom notes */}
            <div className="card">
              <label className="input-label mb-2 block">
                Custom Notes <span className="text-ink-400 font-normal normal-case">(optional)</span>
              </label>
              <textarea
                value={customNotes}
                onChange={e => setCustomNotes(e.target.value)}
                rows={3}
                placeholder="E.g. Emphasise media rights upside, mention recent franchise valuations..."
                className="input resize-none"
              />
            </div>

            <button
              type="submit"
              disabled={!selectedInvestor || isPending}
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
                      d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.347.347A3.5 3.5 0 0112 18.5a3.5 3.5 0 01-3.09-2.5l-.347-.347z" />
                  </svg>
                  Generate {selectedTypeCfg?.label ?? 'Material'}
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
        </div>

        {/* ── RIGHT: RESULT ──────────────────────────────────────────────── */}
        <div className="lg:col-span-3">
          {result ? (
            <div className="card-elevated space-y-5">

              {/* Result header */}
              <div className="flex items-start justify-between gap-4 flex-wrap">
                <div>
                  <p className="text-2xs font-semibold text-ink-400 uppercase tracking-[0.06em] mb-1">
                    {MATERIAL_TYPES.find(t => t.value === result.material_type)?.label ?? result.material_type}
                  </p>
                  {result.subject_line && (
                    <h2 className="text-sm font-semibold text-ink-900 leading-snug">{result.subject_line}</h2>
                  )}
                  <p className="text-xs text-ink-400 mt-0.5">
                    Material #{result.material_id} ·{' '}
                    {new Date(result.created_at).toLocaleDateString('en-US', {
                      month: 'short', day: 'numeric', year: 'numeric'
                    })}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={handleCopy}
                  className={`btn-secondary text-xs flex items-center gap-1.5 flex-shrink-0 ${copied ? 'text-pos-text' : ''}`}
                >
                  {copied ? (
                    <>
                      <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2.5}>
                        <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
                      </svg>
                      Copied
                    </>
                  ) : (
                    <>
                      <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                        <path strokeLinecap="round" strokeLinejoin="round"
                          d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                      </svg>
                      Copy
                    </>
                  )}
                </button>
              </div>

              <div className="divider" />

              {/* Content */}
              <ContentBlock result={result} />

              {/* Footer */}
              <div className="border-t border-ink-100 pt-4">
                <p className="text-2xs text-ink-400">
                  Generated by Juggernaut AI · GPT-4o · Personalised for{' '}
                  {investors.find(i => i.investor_id === result.investor_id)?.name ?? result.investor_id}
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
                  <p className="text-ink-600 text-sm font-medium">Generating outreach material…</p>
                  <p className="text-ink-400 text-xs mt-1">The AI agent is personalising content for this investor.</p>
                </>
              ) : (
                <>
                  <div className="w-10 h-10 rounded-md bg-ink-100 flex items-center justify-center mb-3">
                    <svg className="w-5 h-5 text-ink-300" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
                      <path strokeLinecap="round" strokeLinejoin="round"
                        d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
                    </svg>
                  </div>
                  <p className="text-ink-600 text-sm font-medium">No material generated yet</p>
                  <p className="text-ink-400 text-xs mt-1">
                    Select an investor and material type, then click Generate.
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
