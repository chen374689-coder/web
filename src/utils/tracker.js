import { trackUserEvent } from '@/api'

const SESSION_KEY = 'sanwild-session-v1'
let memorySessionId = ''

function generateSessionId() {
  const randomPart =
    typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function'
      ? crypto.randomUUID().replace(/-/g, '').slice(0, 12)
      : Math.random().toString(36).slice(2, 14)
  return `sw-${Date.now().toString(36)}-${randomPart}`
}

export function getSessionId() {
  if (memorySessionId) return memorySessionId

  try {
    const existing = window.localStorage.getItem(SESSION_KEY)
    if (existing) {
      memorySessionId = existing
      return existing
    }
    const next = generateSessionId()
    window.localStorage.setItem(SESSION_KEY, next)
    memorySessionId = next
    return next
  } catch {
    memorySessionId = generateSessionId()
    return memorySessionId
  }
}

export function trackEvent(
  eventType,
  { page = '', productId = '', storeId = '', meta = {} } = {},
) {
  if (!eventType) return Promise.resolve()

  const resolvedPage =
    page || (typeof window !== 'undefined' ? window.location.pathname : '')

  try {
    return Promise.resolve(
      trackUserEvent({
        sessionId: getSessionId(),
        eventType,
        page: resolvedPage,
        productId: productId || '',
        storeId: storeId || '',
        meta: meta && typeof meta === 'object' ? meta : {},
      }),
    ).catch(() => {})
  } catch {
    return Promise.resolve()
  }
}
