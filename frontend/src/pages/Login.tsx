import { useState } from 'react'
import { login } from '../services/api'

interface LoginProps { onLoginSuccess?: () => void }

export default function Login({ onLoginSuccess }: LoginProps) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [loading,  setLoading]  = useState(false)
  const [error,    setError]    = useState<string | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!username.trim() || !password) return
    setLoading(true)
    setError(null)
    try {
      const data = await login(username.trim(), password)
      localStorage.setItem('access_token', data.access_token)
      if (onLoginSuccess) onLoginSuccess()
      else window.location.href = '/'
    } catch (err) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(msg || 'Invalid credentials. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex">

      {/* Left — dark brand panel */}
      <div className="hidden lg:flex lg:w-2/5 flex-col justify-between px-12 py-10"
           style={{ background: '#0d1117' }}>
        <div>
          <p className="text-white text-sm font-semibold tracking-tight">Juggernaut AI</p>
          <p className="text-white/30 text-xs mt-0.5">Capital Partners</p>
        </div>

        <div className="max-w-xs">
          <h2 className="text-2xl font-semibold text-white leading-snug tracking-tight">
            Investor intelligence<br />for women's sports
          </h2>
          <p className="text-white/40 text-sm leading-relaxed mt-4">
            Identify, score, and engage institutional investors for
            WNBA and NWSL opportunities using AI-powered market analysis.
          </p>
        </div>

        <p className="text-white/15 text-xs">
          Juggernaut Capital Partners
        </p>
      </div>

      {/* Right — form */}
      <div className="flex-1 flex items-center justify-center bg-white px-8 py-12">
        <div className="w-full max-w-[340px]">

          {/* Mobile wordmark */}
          <div className="lg:hidden mb-10">
            <p className="text-ink-900 text-sm font-semibold">Juggernaut AI</p>
            <p className="text-ink-400 text-xs mt-0.5">Capital Partners</p>
          </div>

          <h1 className="text-lg font-semibold text-ink-900 mb-1 tracking-tight">Sign in</h1>
          <p className="text-ink-500 text-sm mb-8">Enter your credentials to continue</p>

          <form onSubmit={handleSubmit} className="space-y-4">
            {error && (
              <div className="alert-error text-xs">
                <svg className="w-3.5 h-3.5 flex-shrink-0 mt-px" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
                </svg>
                {error}
              </div>
            )}

            <div>
              <label htmlFor="username" className="input-label">Username</label>
              <input id="username" type="text" autoComplete="username" autoFocus required
                value={username} onChange={(e) => setUsername(e.target.value)}
                className="input" placeholder="username" />
            </div>

            <div>
              <label htmlFor="password" className="input-label">Password</label>
              <input id="password" type="password" autoComplete="current-password" required
                value={password} onChange={(e) => setPassword(e.target.value)}
                className="input" placeholder="••••••••" />
            </div>

            <button type="submit" disabled={loading} className="btn-primary w-full justify-center mt-2">
              {loading ? <><span className="spinner" /> Signing in…</> : 'Sign In'}
            </button>
          </form>

          <p className="text-center text-xs text-ink-300 mt-10">
            IBM AI Builders Challenge
          </p>
        </div>
      </div>
    </div>
  )
}

// Made with Bob
