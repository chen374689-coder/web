export function formatPrice(value) {
  return `¥${Number(value || 0).toFixed(0)}`
}

export function isStoreOpen(store, date = new Date()) {
  const hour = date.getHours() + date.getMinutes() / 60
  return hour >= store.openHour && hour < store.closeHour
}

export function todayISO(date = new Date()) {
  const offset = date.getTimezoneOffset()
  return new Date(date.getTime() - offset * 60_000).toISOString().slice(0, 10)
}

export function pickupSlots(date = new Date()) {
  const hour = date.getHours()
  const slots = ['30 分钟后', '1 小时后', '今天 15:00', '今天 18:00', '明天 10:00']
  return hour >= 20 ? slots.slice(2) : slots
}

export function makeOrderNumber() {
  const stamp = new Date().toISOString().slice(2, 10).replaceAll('-', '')
  const random = Math.random().toString(36).slice(2, 6).toUpperCase()
  return `SW-${stamp}-${random}`
}

export function optionLabel(options = []) {
  return options
    .filter((item) => item.value !== 'none')
    .map((item) => item.valueLabel)
    .join(' · ')
}
