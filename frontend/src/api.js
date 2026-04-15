const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000'

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  })

  if (!response.ok) {
    const payload = await response.json().catch(() => ({ detail: '请求失败' }))
    throw new Error(payload.detail || '请求失败')
  }

  return response.json()
}

export const api = {
  getSettings() {
    return request('/api/settings')
  },
  saveSettings(payload) {
    return request('/api/settings', {
      method: 'PUT',
      body: JSON.stringify(payload),
    })
  },
  generate(payload) {
    return request('/api/generate', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  },
  exportHtml(payload) {
    return request('/api/export/html', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  },
  exportGeogebra(payload) {
    return request('/api/export/geogebra', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
  },
}

