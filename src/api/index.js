import { request } from './client'

export function getProducts(params = {}) {
  const query = new URLSearchParams()
  if (params.category && params.category !== 'all') query.set('category', params.category)
  if (params.q) query.set('q', params.q)
  const suffix = query.toString() ? `?${query}` : ''
  return request(`/api/products${suffix}`)
}

export function getProduct(id) {
  return request(`/api/products/${encodeURIComponent(id)}`)
}

export function getBeans() {
  return request('/api/beans')
}

export function getBean(id) {
  return request(`/api/beans/${encodeURIComponent(id)}`)
}

export function getStores() {
  return request('/api/stores')
}

export function createOrder(payload) {
  return request('/api/orders', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function getOrder(orderNo) {
  return request(`/api/orders/${encodeURIComponent(orderNo)}`)
}

export function getHealth() {
  return request('/api/health')
}

export function getAiStatus() {
  return request('/api/ai/status')
}

export function askBeanAi(payload) {
  return request('/api/ai/beans/chat', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function trackUserEvent(payload) {
  return request('/api/events', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function createBooking(payload) {
  return request('/api/bookings', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function getBookings(params = {}) {
  const query = new URLSearchParams()
  if (params.phone) query.set('phone', params.phone)
  if (params.limit != null && params.limit !== '') query.set('limit', String(params.limit))
  const suffix = query.toString() ? `?${query}` : ''
  return request(`/api/bookings${suffix}`)
}

export function getRecommendations(productIds = [], limit = 4) {
  const ids = Array.isArray(productIds)
    ? productIds.map((id) => String(id || '').trim()).filter(Boolean)
    : String(productIds || '')
        .split(',')
        .map((id) => id.trim())
        .filter(Boolean)

  const query = new URLSearchParams()
  if (ids.length) query.set('productIds', ids.join(','))
  if (limit != null) query.set('limit', String(limit))
  const suffix = query.toString() ? `?${query}` : ''
  return request(`/api/recommendations${suffix}`)
}

export function getAnalyticsOverview({ storeId = 'all', days = 30 } = {}) {
  const query = new URLSearchParams()
  if (storeId) query.set('storeId', storeId)
  if (days != null) query.set('days', String(days))
  const suffix = query.toString() ? `?${query}` : ''
  return request(`/api/analytics/overview${suffix}`)
}

export function refreshAnalytics(payload = { storeId: 'all', days: 30 }) {
  return request('/api/analytics/refresh', {
    method: 'POST',
    body: JSON.stringify({
      storeId: payload?.storeId ?? 'all',
      days: payload?.days ?? 30,
    }),
  })
}

export function askAnalystAi(payload) {
  return request('/api/ai/analyst/chat', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function generateAnalystReport(payload = { storeId: 'all', days: 30 }) {
  return request('/api/ai/analyst/report', {
    method: 'POST',
    body: JSON.stringify({
      storeId: payload?.storeId ?? 'all',
      days: payload?.days ?? 30,
    }),
  })
}
