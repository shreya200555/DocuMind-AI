export const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export function token() {
  return localStorage.getItem('documind_token')
}

export function shouldRetryStatus(status) {
  return [502, 503, 504].includes(status)
}

export async function fetchWithRetry(fetchFunction, url, options = {}, retries = 2) {
  let lastError
  for (let attempt = 0; attempt <= retries; attempt += 1) {
    try {
      const response = await fetchFunction(url, options)
      if (shouldRetryStatus(response.status) && attempt < retries) continue
      return response
    } catch (error) {
      lastError = error
      if (attempt === retries) throw error
    }
  }
  throw lastError
}

export async function api(path, options = {}) {
  const headers = new Headers(options.headers || {})
  if (token()) headers.set('Authorization', `Bearer ${token()}`)
  if (!(options.body instanceof FormData) && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json')
  }
  const response = await fetchWithRetry(fetch, `${API_URL}${path}`, { ...options, headers }, 2)
  if (!response.ok) {
    const body = await response.json().catch(() => ({ detail: 'Request failed' }))
    throw new Error(body.detail || 'Request failed')
  }
  if (response.status === 204) return null
  return response.json()
}
