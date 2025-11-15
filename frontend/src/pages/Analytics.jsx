import React, { useState, useEffect } from 'react'
import { getStats, getTelemetry } from '../api'
import { BarChart, Bar, LineChart, Line, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import './Analytics.css'

const COLORS = ['#4f46e5', '#06b6d4', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899']

function Analytics() {
  const [stats, setStats] = useState(null)
  const [recentRequests, setRecentRequests] = useState([])
  const [loading, setLoading] = useState(true)
  const [dateRange, setDateRange] = useState('today')

  useEffect(() => {
    loadData()
  }, [dateRange])

  const loadData = async () => {
    setLoading(true)
    try {
      const { startDate, endDate } = getDateRange()

      const [statsData, telemetryData] = await Promise.all([
        getStats(startDate, endDate),
        getTelemetry({ limit: 20 })
      ])

      setStats(statsData)
      setRecentRequests(telemetryData)
    } catch (err) {
      console.error('Failed to load analytics:', err)
    } finally {
      setLoading(false)
    }
  }

  const getDateRange = () => {
    const now = new Date()
    let startDate = null

    if (dateRange === 'today') {
      startDate = new Date(now.setHours(0, 0, 0, 0)).toISOString()
    } else if (dateRange === 'week') {
      startDate = new Date(now.setDate(now.getDate() - 7)).toISOString()
    } else if (dateRange === 'month') {
      startDate = new Date(now.setDate(now.getDate() - 30)).toISOString()
    }

    return { startDate, endDate: new Date().toISOString() }
  }

  const formatCost = (cost) => {
    return `$${cost.toFixed(6)}`
  }

  const formatLatency = (ms) => {
    return `${Math.round(ms)}ms`
  }

  if (loading) {
    return (
      <div className="page">
        <div className="loading-container">
          <div className="spinner" />
          <p>Loading analytics...</p>
        </div>
      </div>
    )
  }

  if (!stats) {
    return (
      <div className="page">
        <div className="error-message">Failed to load analytics data</div>
      </div>
    )
  }

  // Prepare chart data
  const modelRequestsData = Object.entries(stats.requests_by_model).map(([name, count]) => ({
    name,
    requests: count
  }))

  const modelCostData = Object.entries(stats.cost_by_model).map(([name, cost]) => ({
    name,
    cost
  }))

  const modelLatencyData = Object.entries(stats.avg_latency_by_model).map(([name, latency]) => ({
    name,
    latency: Math.round(latency)
  }))

  return (
    <div className="page analytics-page">
      <div className="page-header">
        <div>
          <h1>Analytics Dashboard</h1>
          <p>Real-time insights into routing performance and costs</p>
        </div>

        <div className="date-range-selector">
          <button
            className={`range-btn ${dateRange === 'today' ? 'active' : ''}`}
            onClick={() => setDateRange('today')}
          >
            Today
          </button>
          <button
            className={`range-btn ${dateRange === 'week' ? 'active' : ''}`}
            onClick={() => setDateRange('week')}
          >
            Last 7 Days
          </button>
          <button
            className={`range-btn ${dateRange === 'month' ? 'active' : ''}`}
            onClick={() => setDateRange('month')}
          >
            Last 30 Days
          </button>
        </div>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-4 metrics-grid">
        <div className="metric-card">
          <div className="metric-icon">📊</div>
          <div className="metric-value">{stats.total_requests}</div>
          <div className="metric-label">Total Requests</div>
        </div>

        <div className="metric-card">
          <div className="metric-icon">💰</div>
          <div className="metric-value">{formatCost(stats.total_cost)}</div>
          <div className="metric-label">Total Cost</div>
        </div>

        <div className="metric-card">
          <div className="metric-icon">⚡</div>
          <div className="metric-value">{formatLatency(stats.avg_latency_ms)}</div>
          <div className="metric-label">Avg Latency</div>
        </div>

        <div className="metric-card">
          <div className="metric-icon">✅</div>
          <div className="metric-value">{Math.round(stats.success_rate * 100)}%</div>
          <div className="metric-label">Success Rate</div>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-2">
        {/* Requests by Model */}
        <div className="card">
          <div className="card-header">
            <h2>Requests by Model</h2>
            <p>Distribution of requests across models</p>
          </div>
          <div className="chart-container">
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={modelRequestsData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                <XAxis dataKey="name" stroke="#888" angle={-45} textAnchor="end" height={100} />
                <YAxis stroke="#888" />
                <Tooltip
                  contentStyle={{ background: '#1a1a1a', border: '1px solid #333' }}
                  labelStyle={{ color: '#fff' }}
                />
                <Bar dataKey="requests" fill="#4f46e5" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Cost by Model */}
        <div className="card">
          <div className="card-header">
            <h2>Cost by Model</h2>
            <p>Total cost breakdown</p>
          </div>
          <div className="chart-container">
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={modelCostData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, cost }) => `${name}: $${cost.toFixed(4)}`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="cost"
                >
                  {modelCostData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{ background: '#1a1a1a', border: '1px solid #333' }}
                  formatter={(value) => formatCost(value)}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Latency by Model */}
        <div className="card">
          <div className="card-header">
            <h2>Average Latency by Model</h2>
            <p>Performance comparison</p>
          </div>
          <div className="chart-container">
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={modelLatencyData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                <XAxis dataKey="name" stroke="#888" angle={-45} textAnchor="end" height={100} />
                <YAxis stroke="#888" />
                <Tooltip
                  contentStyle={{ background: '#1a1a1a', border: '1px solid #333' }}
                  formatter={(value) => `${value}ms`}
                />
                <Bar dataKey="latency" fill="#10b981" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Token Usage */}
        <div className="card">
          <div className="card-header">
            <h2>Token Usage</h2>
            <p>Total tokens processed</p>
          </div>
          <div className="stat-box">
            <div className="big-stat">{stats.total_tokens.toLocaleString()}</div>
            <div className="stat-label">Total Tokens</div>
            <div className="stat-detail">
              Avg per request: {Math.round(stats.total_tokens / stats.total_requests).toLocaleString()}
            </div>
          </div>
        </div>
      </div>

      {/* Recent Requests */}
      <div className="card">
        <div className="card-header">
          <h2>Recent Requests</h2>
          <p>Last 20 routing decisions</p>
        </div>

        <div className="table-container">
          <table className="data-table">
            <thead>
              <tr>
                <th>Time</th>
                <th>Task</th>
                <th>Model</th>
                <th>Complexity</th>
                <th>Latency</th>
                <th>Tokens</th>
                <th>Cost</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {recentRequests.map((req) => (
                <tr key={req.id}>
                  <td>{new Date(req.timestamp).toLocaleTimeString()}</td>
                  <td className="task-preview">{req.task_preview}</td>
                  <td>{req.selected_model}</td>
                  <td>{req.complexity_score}/10</td>
                  <td>{req.latency_ms}ms</td>
                  <td>{req.tokens_used.toLocaleString()}</td>
                  <td>{formatCost(req.cost)}</td>
                  <td>
                    {req.success ? (
                      <span className="badge badge-success">Success</span>
                    ) : (
                      <span className="badge badge-error">Failed</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

export default Analytics
