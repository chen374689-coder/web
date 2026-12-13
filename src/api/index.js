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
