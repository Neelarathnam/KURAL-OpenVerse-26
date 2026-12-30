const API_BASE = (import.meta.env.VITE_API_URL || '/api').replace(/\/$/, '')
const API_ORIGIN = API_BASE.replace(/\/api$/, '')

function getToken() {
  return localStorage.getItem('kural_token')
}

function setToken(token) {
  if (token) localStorage.setItem('kural_token', token)
  else localStorage.removeItem('kural_token')
}

async function request(path, options = {}) {
  const headers = { 'Content-Type': 'application/json', ...options.headers }
  const token = getToken()
  if (token) headers.Authorization = `Bearer ${token}`

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers })
  const data = await res.json().catch(() => ({}))

  if (!res.ok) {
    const message = data.detail || data.message || `Request failed (${res.status})`
    throw new Error(typeof message === 'string' ? message : JSON.stringify(message))
  }
  return data
}

export const api = {
  getToken,
  setToken,

  async health() {
    const res = await fetch(`${API_ORIGIN}/health`)
    return res.json()
  },

  async login(email, password) {
    const data = await request('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    })
    setToken(data.access_token)
    return data
  },

  async register({ name, email, password, college, department }) {
    const data = await request('/auth/register', {
      method: 'POST',
      body: JSON.stringify({ name, email, password, college, department }),
    })
    setToken(data.access_token)
    return data
  },

  async me() {
    return request('/auth/me')
  },

  async chat(content, conversationId = null) {
    return request('/chat', {
      method: 'POST',
      body: JSON.stringify({ content, conversation_id: conversationId }),
    })
  },

  async getDashboard() {
    return request('/analytics/dashboard')
  },

  async getEmotionHistory(limit = 50) {
    return request(`/analytics/emotion-history?limit=${limit}`)
  },

  async getConversations() {
    return request('/analytics/conversations')
  },

  async getConversationMessages(conversationId) {
    return request(`/analytics/conversations/${conversationId}/messages`)
  },

  async getConversationAnalyses(conversationId) {
    return request(`/analytics/conversations/${conversationId}/analyses`)
  },

  async getAdminStats() {
    return request('/analytics/admin/stats')
  },

  async getModelStatus() {
    return request('/model/status')
  },

  async listDemoScenarios() {
    return request('/demo/scenarios')
  },

  async runDemo(scenarioId) {
    return request('/demo/run', {
      method: 'POST',
      body: JSON.stringify({ scenario_id: scenarioId }),
    })
  },

  async resetDemo() {
    return request('/demo/reset', { method: 'POST' })
  },

  logout() {
    setToken(null)
    localStorage.removeItem('kural_user')
  },
}
