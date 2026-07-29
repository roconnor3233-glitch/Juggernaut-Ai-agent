import { useQuery } from '@tanstack/react-query'
import { getDashboardMetrics } from '../services/api'
import { LineChart, Line, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'

// ---- Shared domain types --------------------------------------------------

interface MarketHealth {
  wnba_score: number
  nwsl_score: number
  trend: 'up' | 'down' | 'stable'
}

interface Opportunity {
  league: string
  opportunity_type: string
  score: number
  estimated_return: number
}

interface InvestorPipeline {
  total_identified: number
  high_priority: number
  contacted: number
  in_discussion: number
}

interface Insight {
  title: string
  summary: string
  date: string
  priority: 'high' | 'medium' | 'low'
}

interface DashboardMetrics {
  market_health: MarketHealth
  top_opportunities: Opportunity[]
  investor_pipeline: InvestorPipeline
  recent_insights: Insight[]
}

// ---------------------------------------------------------------------------

export default function Dashboard() {
  const { data: metrics, isLoading, error } = useQuery<DashboardMetrics>({
    queryKey: ['dashboard-metrics'],
    queryFn: getDashboardMetrics,
  })

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-lg text-gray-600 dark:text-gray-400">Loading dashboard...</div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-lg p-4">
        <p className="text-red-800 dark:text-red-200">Error loading dashboard metrics</p>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
          Executive Dashboard
        </h1>
        <p className="mt-2 text-gray-600 dark:text-gray-400">
          Real-time investment intelligence for WNBA and NWSL opportunities
        </p>
      </div>

      {/* Market Health */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
            WNBA Market Health
          </h3>
          <div className="flex items-baseline">
            <span className="text-4xl font-bold text-primary-600">
              {metrics?.market_health?.wnba_score?.toFixed(1) || '0.0'}
            </span>
            <span className="ml-2 text-gray-600 dark:text-gray-400">/10</span>
          </div>
          <div className="mt-2">
            <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
              metrics?.market_health?.trend === 'up' 
                ? 'bg-green-100 text-green-800 dark:bg-green-900/20 dark:text-green-400'
                : metrics?.market_health?.trend === 'down'
                ? 'bg-red-100 text-red-800 dark:bg-red-900/20 dark:text-red-400'
                : 'bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-300'
            }`}>
              {metrics?.market_health?.trend === 'up' ? '↑ Trending Up' : 
               metrics?.market_health?.trend === 'down' ? '↓ Trending Down' : 
               '→ Stable'}
            </span>
          </div>
        </div>

        <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
            NWSL Market Health
          </h3>
          <div className="flex items-baseline">
            <span className="text-4xl font-bold text-primary-600">
              {metrics?.market_health?.nwsl_score?.toFixed(1) || '0.0'}
            </span>
            <span className="ml-2 text-gray-600 dark:text-gray-400">/10</span>
          </div>
          <div className="mt-2">
            <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-300">
              Market Analysis
            </span>
          </div>
        </div>

        <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-2">
            Investor Pipeline
          </h3>
          <div className="flex items-baseline">
            <span className="text-4xl font-bold text-primary-600">
              {metrics?.investor_pipeline?.total_identified || 0}
            </span>
            <span className="ml-2 text-gray-600 dark:text-gray-400">investors</span>
          </div>
          <div className="mt-2 text-sm text-gray-600 dark:text-gray-400">
            {metrics?.investor_pipeline?.high_priority || 0} high priority
          </div>
        </div>
      </div>

      {/* Top Opportunities */}
      <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6">
        <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
          Top Investment Opportunities
        </h2>
        {metrics?.top_opportunities && metrics.top_opportunities.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200 dark:divide-gray-700">
              <thead>
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                    League
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                    Opportunity
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                    Score
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-400 uppercase tracking-wider">
                    Est. Return (IRR)
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200 dark:divide-gray-700">
                {metrics.top_opportunities.map((opp: Opportunity, idx: number) => (
                  <tr key={idx}>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900 dark:text-white">
                      {opp.league}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600 dark:text-gray-400">
                      {opp.opportunity_type}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-600 dark:text-gray-400">
                      {opp.score?.toFixed(1)}/10
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-semibold text-green-600 dark:text-green-400">
                      {(opp.estimated_return * 100).toFixed(1)}%
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="text-gray-600 dark:text-gray-400">No opportunities available yet. Run market analysis to generate insights.</p>
        )}
      </div>

      {/* Recent Insights */}
      <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6">
        <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
          Recent Insights
        </h2>
        {metrics?.recent_insights && metrics.recent_insights.length > 0 ? (
          <div className="space-y-4">
            {metrics.recent_insights.map((insight: Insight, idx: number) => (
              <div key={idx} className="border-l-4 border-primary-500 pl-4 py-2">
                <div className="flex items-center justify-between">
                  <h3 className="text-sm font-semibold text-gray-900 dark:text-white">
                    {insight.title}
                  </h3>
                  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                    insight.priority === 'high'
                      ? 'bg-red-100 text-red-800 dark:bg-red-900/20 dark:text-red-400'
                      : insight.priority === 'medium'
                      ? 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900/20 dark:text-yellow-400'
                      : 'bg-blue-100 text-blue-800 dark:bg-blue-900/20 dark:text-blue-400'
                  }`}>
                    {insight.priority}
                  </span>
                </div>
                <p className="mt-1 text-sm text-gray-600 dark:text-gray-400">
                  {insight.summary}
                </p>
                <p className="mt-1 text-xs text-gray-500 dark:text-gray-500">
                  {new Date(insight.date).toLocaleDateString()}
                </p>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-gray-600 dark:text-gray-400">No recent insights available.</p>
        )}
      </div>

      {/* Quick Actions */}
      <div className="bg-white dark:bg-gray-800 shadow rounded-lg p-6">
        <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
          Quick Actions
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <a href="/market-analysis" aria-label="Go to Market Analysis">
            <button className="btn-primary w-full">
              Run Market Analysis
            </button>
          </a>
          <a href="/return-prediction" aria-label="Go to Return Prediction">
            <button className="btn-primary w-full">
              Generate Return Forecast
            </button>
          </a>
          <a href="/investor-discovery" aria-label="Go to Investor Discovery">
            <button className="btn-primary w-full">
              Discover Investors
            </button>
          </a>
        </div>
      </div>
    </div>
  )
}

// Made with Bob
