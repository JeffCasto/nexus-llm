import React, { useState, useEffect } from 'react'
import { getModels, updateModel, deleteModel } from '../api'
import './Models.css'

function Models() {
  const [models, setModels] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('all')

  useEffect(() => {
    loadModels()
  }, [])

  const loadModels = async () => {
    setLoading(true)
    try {
      const data = await getModels(false)
      setModels(data)
    } catch (err) {
      console.error('Failed to load models:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleToggleActive = async (modelId, currentStatus) => {
    try {
      await updateModel(modelId, { is_active: !currentStatus })
      await loadModels()
    } catch (err) {
      console.error('Failed to update model:', err)
      alert('Failed to update model')
    }
  }

  const getProviderBadgeClass = (provider) => {
    switch (provider) {
      case 'local_vllm':
        return 'badge-success'
      case 'claude':
        return 'badge-info'
      case 'openai':
        return 'badge-warning'
      default:
        return 'badge-info'
    }
  }

  const getProviderIcon = (provider) => {
    switch (provider) {
      case 'local_vllm':
        return '🖥️'
      case 'claude':
        return '🤖'
      case 'openai':
        return '🌐'
      default:
        return '⚙️'
    }
  }

  const filteredModels = models.filter((model) => {
    if (filter === 'all') return true
    if (filter === 'active') return model.is_active
    if (filter === 'inactive') return !model.is_active
    return model.provider === filter
  })

  if (loading) {
    return (
      <div className="page">
        <div className="loading-container">
          <div className="spinner" />
          <p>Loading models...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="page models-page">
      <div className="page-header">
        <div>
          <h1>Model Management</h1>
          <p>Configure and monitor all available LLM models</p>
        </div>
      </div>

      {/* Filters */}
      <div className="filter-bar">
        <button
          className={`filter-btn ${filter === 'all' ? 'active' : ''}`}
          onClick={() => setFilter('all')}
        >
          All ({models.length})
        </button>
        <button
          className={`filter-btn ${filter === 'active' ? 'active' : ''}`}
          onClick={() => setFilter('active')}
        >
          Active ({models.filter((m) => m.is_active).length})
        </button>
        <button
          className={`filter-btn ${filter === 'inactive' ? 'active' : ''}`}
          onClick={() => setFilter('inactive')}
        >
          Inactive ({models.filter((m) => !m.is_active).length})
        </button>
        <div className="divider" />
        <button
          className={`filter-btn ${filter === 'local_vllm' ? 'active' : ''}`}
          onClick={() => setFilter('local_vllm')}
        >
          🖥️ Local
        </button>
        <button
          className={`filter-btn ${filter === 'claude' ? 'active' : ''}`}
          onClick={() => setFilter('claude')}
        >
          🤖 Claude
        </button>
        <button
          className={`filter-btn ${filter === 'openai' ? 'active' : ''}`}
          onClick={() => setFilter('openai')}
        >
          🌐 OpenAI
        </button>
      </div>

      {/* Models Grid */}
      <div className="models-list">
        {filteredModels.map((model) => (
          <div key={model.id} className={`model-card ${!model.is_active ? 'inactive' : ''}`}>
            <div className="model-card-header">
              <div className="model-title">
                <span className="model-icon">{getProviderIcon(model.provider)}</span>
                <div>
                  <h3>{model.name}</h3>
                  <span className={`badge ${getProviderBadgeClass(model.provider)}`}>
                    {model.provider}
                  </span>
                </div>
              </div>

              <button
                className={`toggle-btn ${model.is_active ? 'active' : ''}`}
                onClick={() => handleToggleActive(model.id, model.is_active)}
              >
                {model.is_active ? '✓ Active' : '○ Inactive'}
              </button>
            </div>

            <div className="model-stats-grid">
              <div className="stat-item">
                <span className="stat-label">Cost/1K tokens</span>
                <span className="stat-value">
                  ${model.cost_per_1k_tokens === 0 ? 'Free' : model.cost_per_1k_tokens.toFixed(4)}
                </span>
              </div>

              <div className="stat-item">
                <span className="stat-label">Avg Latency</span>
                <span className="stat-value">{Math.round(model.avg_latency_ms)}ms</span>
              </div>

              <div className="stat-item">
                <span className="stat-label">Context Window</span>
                <span className="stat-value">{model.context_window.toLocaleString()}</span>
              </div>

              <div className="stat-item">
                <span className="stat-label">Total Requests</span>
                <span className="stat-value">{model.total_requests.toLocaleString()}</span>
              </div>

              <div className="stat-item">
                <span className="stat-label">Total Tokens</span>
                <span className="stat-value">{model.total_tokens_used.toLocaleString()}</span>
              </div>

              <div className="stat-item">
                <span className="stat-label">Total Cost</span>
                <span className="stat-value">${model.total_cost.toFixed(4)}</span>
              </div>
            </div>

            {/* Capabilities */}
            {model.capabilities && Object.keys(model.capabilities).length > 0 && (
              <div className="capabilities">
                <div className="capabilities-label">Capabilities:</div>
                <div className="capabilities-tags">
                  {Object.entries(model.capabilities)
                    .filter(([_, value]) => value === true)
                    .map(([key]) => (
                      <span key={key} className="capability-tag">
                        {key}
                      </span>
                    ))}
                </div>
              </div>
            )}

            {/* Endpoint */}
            <div className="endpoint">
              <span className="endpoint-label">Endpoint:</span>
              <code>{model.endpoint}</code>
            </div>
          </div>
        ))}
      </div>

      {filteredModels.length === 0 && (
        <div className="empty-state">
          <p>No models found matching the current filter</p>
        </div>
      )}
    </div>
  )
}

export default Models
