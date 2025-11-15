import React, { useState, useEffect } from 'react'
import { getRoutingPatterns } from '../api'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts'
import './RoutingInsights.css'

function RoutingInsights() {
  const [patterns, setPatterns] = useState([])
  const [totalRequests, setTotalRequests] = useState(0)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadPatterns()
  }, [])

  const loadPatterns = async () => {
    setLoading(true)
    try {
      const data = await getRoutingPatterns()
      setPatterns(data.patterns)
      setTotalRequests(data.total_requests)
    } catch (err) {
      console.error('Failed to load routing patterns:', err)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="page">
        <div className="loading-container">
          <div className="spinner" />
          <p>Loading routing insights...</p>
        </div>
      </div>
    )
  }

  // Prepare data for complexity chart
  const complexityData = patterns.map((pattern) => ({
    complexity: `Score ${pattern.complexity_score}`,
    avgCost: pattern.avg_cost,
    avgLatency: Math.round(pattern.avg_latency_ms),
    totalRequests: Object.values(pattern.models_selected).reduce((a, b) => a + b, 0)
  }))

  return (
    <div className="page insights-page">
      <div className="page-header">
        <h1>Routing Insights</h1>
        <p>Analyze how the router selects models based on task complexity</p>
      </div>

      {/* Summary */}
      <div className="card">
        <div className="card-header">
          <h2>Overview</h2>
        </div>
        <div className="summary-stats">
          <div className="summary-stat">
            <span className="summary-label">Total Analyzed Requests</span>
            <span className="summary-value">{totalRequests.toLocaleString()}</span>
          </div>
          <div className="summary-stat">
            <span className="summary-label">Complexity Levels</span>
            <span className="summary-value">{patterns.length}</span>
          </div>
        </div>
      </div>

      {/* Complexity vs Cost/Latency */}
      <div className="grid grid-2">
        <div className="card">
          <div className="card-header">
            <h2>Complexity vs Average Cost</h2>
            <p>How task complexity affects routing cost</p>
          </div>
          <div className="chart-container">
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={complexityData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                <XAxis dataKey="complexity" stroke="#888" />
                <YAxis stroke="#888" />
                <Tooltip
                  contentStyle={{ background: '#1a1a1a', border: '1px solid #333' }}
                  formatter={(value, name) =>
                    name === 'avgCost' ? [`$${value.toFixed(6)}`, 'Avg Cost'] : [value, name]
                  }
                />
                <Bar dataKey="avgCost" fill="#f59e0b" name="Avg Cost" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <h2>Complexity vs Average Latency</h2>
            <p>How task complexity affects response time</p>
          </div>
          <div className="chart-container">
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={complexityData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#333" />
                <XAxis dataKey="complexity" stroke="#888" />
                <YAxis stroke="#888" />
                <Tooltip
                  contentStyle={{ background: '#1a1a1a', border: '1px solid #333' }}
                  formatter={(value) => [`${value}ms`, 'Avg Latency']}
                />
                <Bar dataKey="avgLatency" fill="#10b981" name="Avg Latency (ms)" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Pattern Details */}
      <div className="card">
        <div className="card-header">
          <h2>Model Selection by Complexity</h2>
          <p>Which models are chosen for different complexity levels</p>
        </div>

        <div className="patterns-list">
          {patterns.map((pattern) => {
            const totalForComplexity = Object.values(pattern.models_selected).reduce(
              (a, b) => a + b,
              0
            )

            return (
              <div key={pattern.complexity_score} className="pattern-card">
                <div className="pattern-header">
                  <div className="complexity-badge">
                    Complexity Score: <strong>{pattern.complexity_score}/10</strong>
                  </div>
                  <div className="pattern-stats">
                    <span>Requests: {totalForComplexity}</span>
                    <span>Avg Cost: ${pattern.avg_cost.toFixed(6)}</span>
                    <span>Avg Latency: {Math.round(pattern.avg_latency_ms)}ms</span>
                  </div>
                </div>

                <div className="model-distribution">
                  {Object.entries(pattern.models_selected)
                    .sort(([, a], [, b]) => b - a)
                    .map(([model, count]) => {
                      const percentage = ((count / totalForComplexity) * 100).toFixed(1)
                      return (
                        <div key={model} className="distribution-item">
                          <div className="distribution-header">
                            <span className="model-name">{model}</span>
                            <span className="model-count">
                              {count} ({percentage}%)
                            </span>
                          </div>
                          <div className="distribution-bar">
                            <div
                              className="distribution-fill"
                              style={{ width: `${percentage}%` }}
                            />
                          </div>
                        </div>
                      )
                    })}
                </div>
              </div>
            )
          })}
        </div>

        {patterns.length === 0 && (
          <div className="empty-state">
            <p>No routing patterns available yet. Start making requests to see insights.</p>
          </div>
        )}
      </div>

      {/* Insights & Recommendations */}
      <div className="card">
        <div className="card-header">
          <h2>💡 Key Insights</h2>
        </div>

        <div className="insights-list">
          <div className="insight-item">
            <div className="insight-icon">📊</div>
            <div className="insight-content">
              <h4>Cost Optimization</h4>
              <p>
                The router automatically selects cheaper local models for simple tasks (complexity
                1-3) and reserves expensive API models for complex reasoning tasks (8-10).
              </p>
            </div>
          </div>

          <div className="insight-item">
            <div className="insight-icon">⚡</div>
            <div className="insight-content">
              <h4>Performance Patterns</h4>
              <p>
                Higher complexity tasks typically route to larger models with more latency but
                better quality outputs. Consider setting latency constraints for time-sensitive
                tasks.
              </p>
            </div>
          </div>

          <div className="insight-item">
            <div className="insight-icon">🎯</div>
            <div className="insight-content">
              <h4>Model Utilization</h4>
              <p>
                Local models handle {Math.round((patterns.filter((p) => p.complexity_score <= 5).reduce((acc, p) => acc + Object.values(p.models_selected).reduce((a, b) => a + b, 0), 0) / totalRequests) * 100)}% of
                requests, significantly reducing API costs while maintaining quality for
                appropriate tasks.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default RoutingInsights
