import axios from 'axios'

const API_BASE = '/api'

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
})

// ============== Routing ==============

export const routeRequest = async (task, constraints = null, context = null) => {
  const response = await api.post('/route', { task, constraints, context })
  return response.data
}

export const directModelRequest = async (modelName, prompt, maxTokens = 2000, temperature = 0.7) => {
  const response = await api.post(`/direct/${modelName}`, {
    prompt,
    max_tokens: maxTokens,
    temperature,
  })
  return response.data
}

// ============== Models ==============

export const getModels = async (activeOnly = false) => {
  const response = await api.get('/models', { params: { active_only: activeOnly } })
  return response.data
}

export const getModel = async (modelId) => {
  const response = await api.get(`/models/${modelId}`)
  return response.data
}

export const createModel = async (modelData) => {
  const response = await api.post('/models', modelData)
  return response.data
}

export const updateModel = async (modelId, updates) => {
  const response = await api.patch(`/models/${modelId}`, updates)
  return response.data
}

export const deleteModel = async (modelId) => {
  const response = await api.delete(`/models/${modelId}`)
  return response.data
}

// ============== Telemetry ==============

export const getTelemetry = async (params = {}) => {
  const response = await api.get('/telemetry', { params })
  return response.data
}

export const submitFeedback = async (logId, feedback) => {
  const response = await api.post(`/telemetry/${logId}/feedback`, { feedback })
  return response.data
}

// ============== Analytics ==============

export const getStats = async (startDate = null, endDate = null) => {
  const params = {}
  if (startDate) params.start_date = startDate
  if (endDate) params.end_date = endDate
  const response = await api.get('/stats', { params })
  return response.data
}

export const getRoutingPatterns = async () => {
  const response = await api.get('/routing-patterns')
  return response.data
}

// ============== Health ==============

export const getHealth = async () => {
  const response = await api.get('/health')
  return response.data
}

export default api
