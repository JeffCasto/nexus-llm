import React, { useState, useEffect } from 'react'
import { routeRequest, getModels } from '../api'
import './Playground.css'

function Playground() {
  const [task, setTask] = useState('')
  const [context, setContext] = useState('')
  const [maxCost, setMaxCost] = useState('')
  const [maxLatency, setMaxLatency] = useState('')
  const [requiredCapabilities, setRequiredCapabilities] = useState([])
  const [loading, setLoading] = useState(false)
  const [response, setResponse] = useState(null)
  const [error, setError] = useState(null)
  const [models, setModels] = useState([])

  const capabilities = ['reasoning', 'vision', 'code', 'math', 'general', 'multimodal']

  useEffect(() => {
    loadModels()
  }, [])

  const loadModels = async () => {
    try {
      const data = await getModels(true)
      setModels(data)
    } catch (err) {
      console.error('Failed to load models:', err)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError(null)
    setResponse(null)

    try {
      const constraints = {}
      if (maxCost) constraints.max_cost = parseFloat(maxCost)
      if (maxLatency) constraints.max_latency_ms = parseInt(maxLatency)
      if (requiredCapabilities.length > 0) constraints.required_capabilities = requiredCapabilities

      const result = await routeRequest(
        task,
        Object.keys(constraints).length > 0 ? constraints : null,
        context || null
      )

      setResponse(result)
    } catch (err) {
      setError(err.response?.data?.detail || err.message || 'Failed to route request')
    } finally {
      setLoading(false)
    }
  }

  const toggleCapability = (cap) => {
    setRequiredCapabilities((prev) =>
      prev.includes(cap) ? prev.filter((c) => c !== cap) : [...prev, cap]
    )
  }

  return (
    <div className="page playground-page">
      <div className="page-header">
        <h1>Playground</h1>
        <p>Test the intelligent routing system with your own tasks</p>
      </div>

      <div className="grid grid-2">
        {/* Input Section */}
        <div className="card">
          <div className="card-header">
            <h2>Request</h2>
          </div>

          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label className="input-label">Task *</label>
              <textarea
                className="input"
                value={task}
                onChange={(e) => setTask(e.target.value)}
                placeholder="Enter your task or question..."
                required
              />
            </div>

            <div className="form-group">
              <label className="input-label">Context (optional)</label>
              <textarea
                className="input"
                value={context}
                onChange={(e) => setContext(e.target.value)}
                placeholder="Previous conversation context..."
                style={{ minHeight: '80px' }}
              />
            </div>

            <div className="constraints-section">
              <h3>Constraints</h3>

              <div className="grid grid-2">
                <div className="form-group">
                  <label className="input-label">Max Cost ($)</label>
                  <input
                    type="number"
                    className="input"
                    value={maxCost}
                    onChange={(e) => setMaxCost(e.target.value)}
                    placeholder="0.01"
                    step="0.001"
                    min="0"
                  />
                </div>

                <div className="form-group">
                  <label className="input-label">Max Latency (ms)</label>
                  <input
                    type="number"
                    className="input"
                    value={maxLatency}
                    onChange={(e) => setMaxLatency(e.target.value)}
                    placeholder="1000"
                    step="100"
                    min="0"
                  />
                </div>
              </div>

              <div className="form-group">
                <label className="input-label">Required Capabilities</label>
                <div className="capabilities-grid">
                  {capabilities.map((cap) => (
                    <button
                      key={cap}
                      type="button"
                      className={`capability-btn ${
                        requiredCapabilities.includes(cap) ? 'active' : ''
                      }`}
                      onClick={() => toggleCapability(cap)}
                    >
                      {cap}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            <button type="submit" className="btn btn-primary" disabled={loading || !task}>
              {loading ? (
                <>
                  <div className="spinner" />
                  Routing...
                </>
              ) : (
                'Route Request'
              )}
            </button>
          </form>
        </div>

        {/* Response Section */}
        <div className="card">
          <div className="card-header">
            <h2>Response</h2>
          </div>

          {error && (
            <div className="error-message">
              <strong>Error:</strong> {error}
            </div>
          )}

          {response && (
            <div className="response-container">
              {/* Routing Decision */}
              <div className="routing-info">
                <div className="routing-badge">
                  <span className="label">Selected Model:</span>
                  <span className="value">{response.model_used}</span>
                </div>
                <div className="routing-badge">
                  <span className="label">Complexity:</span>
                  <span className="value">{response.routing_decision.complexity_score}/10</span>
                </div>
                <div className="routing-badge">
                  <span className="label">Latency:</span>
                  <span className="value">{response.latency_ms}ms</span>
                </div>
                <div className="routing-badge">
                  <span className="label">Cost:</span>
                  <span className="value">${response.cost.toFixed(6)}</span>
                </div>
              </div>

              <div className="reasoning-box">
                <strong>Routing Reasoning:</strong>
                <p>{response.routing_decision.reasoning}</p>
              </div>

              {/* LLM Response */}
              <div className="llm-response">
                <strong>Model Response:</strong>
                <div className="response-text">{response.response}</div>
              </div>

              {/* Metadata */}
              <div className="metadata">
                <div className="metadata-item">
                  <span>Tokens Used:</span>
                  <strong>{response.tokens_used.toLocaleString()}</strong>
                </div>
                <div className="metadata-item">
                  <span>Estimated Tokens:</span>
                  <strong>{response.routing_decision.estimated_tokens.toLocaleString()}</strong>
                </div>
                {response.routing_decision.fallback_model && (
                  <div className="metadata-item">
                    <span>Fallback Model:</span>
                    <strong>{response.routing_decision.fallback_model}</strong>
                  </div>
                )}
              </div>
            </div>
          )}

          {!response && !error && !loading && (
            <div className="empty-state">
              <p>Submit a task to see the routing decision and response</p>
            </div>
          )}
        </div>
      </div>

      {/* Active Models */}
      <div className="card">
        <div className="card-header">
          <h2>Active Models ({models.length})</h2>
        </div>
        <div className="models-grid">
          {models.map((model) => (
            <div key={model.id} className="model-card-small">
              <div className="model-name">{model.name}</div>
              <div className="model-provider">{model.provider}</div>
              <div className="model-stats">
                <span>Cost: ${model.cost_per_1k_tokens.toFixed(4)}/1K</span>
                <span>Latency: {Math.round(model.avg_latency_ms)}ms</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default Playground
