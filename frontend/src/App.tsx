import { BrowserRouter as Router, Routes, Route, Link, Navigate } from 'react-router-dom'
import ErrorBoundary from './components/ErrorBoundary'
import Dashboard from './pages/Dashboard'
import MarketAnalysis from './pages/MarketAnalysis'
import ReturnPrediction from './pages/ReturnPrediction'
import InvestorDiscovery from './pages/InvestorDiscovery'
import Login from './pages/Login'

/** Returns true if a JWT access token is present in localStorage. */
function isAuthenticated(): boolean {
  return !!localStorage.getItem('access_token')
}

/** Wrapper that redirects to /login when not authenticated. */
function ProtectedRoute({ element }: { element: JSX.Element }) {
  return isAuthenticated() ? element : <Navigate to="/login" replace />
}

function App() {
  return (
    <ErrorBoundary>
      <Router>
        <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
          {/* Navigation — hidden on login page */}
          {isAuthenticated() && (
            <nav className="bg-white dark:bg-gray-800 shadow-sm">
              <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex justify-between h-16">
                  <div className="flex">
                    <div className="flex-shrink-0 flex items-center">
                      <h1 className="text-2xl font-bold text-primary-600">
                        Juggernaut AI
                      </h1>
                    </div>
                    <div className="hidden sm:ml-6 sm:flex sm:space-x-8">
                      <Link
                        to="/"
                        className="border-primary-500 text-gray-900 dark:text-white inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium"
                      >
                        Dashboard
                      </Link>
                      <Link
                        to="/market-analysis"
                        className="border-transparent text-gray-500 dark:text-gray-300 hover:border-gray-300 hover:text-gray-700 dark:hover:text-white inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium"
                      >
                        Market Analysis
                      </Link>
                      <Link
                        to="/return-prediction"
                        className="border-transparent text-gray-500 dark:text-gray-300 hover:border-gray-300 hover:text-gray-700 dark:hover:text-white inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium"
                      >
                        Return Prediction
                      </Link>
                      <Link
                        to="/investor-discovery"
                        className="border-transparent text-gray-500 dark:text-gray-300 hover:border-gray-300 hover:text-gray-700 dark:hover:text-white inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium"
                      >
                        Investor Discovery
                      </Link>
                    </div>
                  </div>
                  <div className="flex items-center">
                    <button
                      onClick={() => {
                        localStorage.removeItem('access_token')
                        window.location.href = '/login'
                      }}
                      className="text-sm text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-white"
                    >
                      Sign Out
                    </button>
                  </div>
                </div>
              </div>
            </nav>
          )}

          {/* Main Content */}
          <main className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
            <Routes>
              <Route path="/login" element={<Login />} />
              <Route path="/" element={<ProtectedRoute element={<Dashboard />} />} />
              <Route path="/market-analysis" element={<ProtectedRoute element={<MarketAnalysis />} />} />
              <Route path="/return-prediction" element={<ProtectedRoute element={<ReturnPrediction />} />} />
              <Route path="/investor-discovery" element={<ProtectedRoute element={<InvestorDiscovery />} />} />
              {/* Catch-all: redirect unknown routes to dashboard */}
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </main>
        </div>
      </Router>
    </ErrorBoundary>
  )
}

export default App

// Made with Bob
