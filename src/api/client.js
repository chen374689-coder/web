const API_BASE = import.meta.env.VITE_API_BASE || ''

export async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
  })

  const payload = await response.json().catch(() => null)
  if (!response.ok) {
    throw new Error(payload?.error?.message || `请求失败（${response.status}）`)
  }

  if (payload && typeof payload === 'object' && 'data' in payload) {
    return payload.data
  }
  return payload
}
