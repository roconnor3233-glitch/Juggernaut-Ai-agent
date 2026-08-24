import { BrowserRouter as Router, Routes, Route, Link, Navigate, useLocation } from 'react-router-dom'
import ErrorBoundary from './components/ErrorBoundary'
import Dashboard from './pages/Dashboard'
import MarketAnalysis from './pages/MarketAnalysis'
import ReturnPrediction from './pages/ReturnPrediction'
import InvestorDiscovery from './pages/InvestorDiscovery'
import Outreach from './pages/Outreach'
import Reports from './pages/Reports'
import Login from './pages/Login'

function isAuthenticated(): boolean {
  return !!localStorage.getItem('access_token')
}
function ProtectedRoute({ element }: { element: JSX.Element }) {
  return isAuthenticated() ? element : <Navigate to="/login" replace />
}

const NAV_LINKS = [
  {
    to: '/',
    label: 'Dashboard',
    icon: (
      <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.75}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
      </svg>
    ),
  },
  {
    to: '/market-analysis',
    label: 'Market Analysis',
    icon: (
      <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.75}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
      </svg>
    ),
  },
  {
    to: '/return-prediction',
    label: 'Return Prediction',
    icon: (
      <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.75}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
      </svg>
    ),
  },
  {
    to: '/investor-discovery',
    label: 'Investor Discovery',
    icon: (
      <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.75}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0z" />
      </svg>
    ),
  },
  {
    to: '/outreach',
    label: 'Outreach',
    icon: (
      <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.75}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
      </svg>
    ),
  },
  {
    to: '/reports',
    label: 'Reports',
    icon: (
      <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.75}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
      </svg>
    ),
  },
]

function Sidebar() {
  const location = useLocation()
  return (
    <aside className="sidebar">
      {/* Wordmark */}
      <div className="px-5 pt-6 pb-5 border-b border-sidebar-border">
        <p className="text-white text-sm font-semibold leading-none tracking-tight">Juggernaut AI</p>
        <p className="text-white/35 text-xs mt-1 leading-none">Capital Partners</p>
      </div>

      {/* Nav */}
      <nav className="flex-1 px-3 pt-4 space-y-px">
        {NAV_LINKS.map(({ to, label, icon }) => {
          const active = location.pathname === to
          return (
            <Link
              key={to}
              to={to}
              className={`flex items-center gap-2.5 px-2.5 py-2 rounded text-sm transition-colors duration-100 ${
                active
                  ? 'bg-white/10 text-white font-medium'
                  : 'text-white/40 hover:text-white/80 hover:bg-white/5 font-normal'
              }`}
            >
              <span className={active ? 'text-white/70' : 'text-white/25'}>{icon}</span>
              {label}
            </Link>
          )
        })}
      </nav>

      {/* Footer */}
      <div className="px-3 pb-4 pt-3 border-t border-sidebar-border mt-auto">
        <button
          onClick={() => { localStorage.removeItem('access_token'); window.location.href = '/login' }}
          className="w-full flex items-center gap-2.5 px-2.5 py-2 rounded text-sm text-white/30 hover:text-white/70 hover:bg-white/5 transition-colors duration-100"
        >
          <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.75}>
            <path strokeLinecap="round" strokeLinejoin="round" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
          </svg>
          Sign out
        </button>
      </div>
    </aside>
  )
}

function App() {
  return (
    <ErrorBoundary>
      <Router>
        {isAuthenticated() ? (
          <div className="app-shell">
            <Sidebar />
            <div className="main-content">
              <div className="max-w-5xl mx-auto px-8 py-8">
                <Routes>
                  <Route path="/"                   element={<ProtectedRoute element={<Dashboard />} />} />
                  <Route path="/market-analysis"    element={<ProtectedRoute element={<MarketAnalysis />} />} />
                  <Route path="/return-prediction"  element={<ProtectedRoute element={<ReturnPrediction />} />} />
                  <Route path="/investor-discovery" element={<ProtectedRoute element={<InvestorDiscovery />} />} />
                  <Route path="/outreach"           element={<ProtectedRoute element={<Outreach />} />} />
                  <Route path="/reports"            element={<ProtectedRoute element={<Reports />} />} />
                  <Route path="*"                   element={<Navigate to="/" replace />} />
                </Routes>
              </div>
            </div>
          </div>
        ) : (
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route path="*"     element={<Navigate to="/login" replace />} />
          </Routes>
        )}
      </Router>
    </ErrorBoundary>
  )
}

export default App

// Made with Bob
