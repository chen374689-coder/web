import { ref } from 'vue'
import { defineStore } from 'pinia'

let seed = 0

export const useUiStore = defineStore('ui', () => {
  const cartOpen = ref(false)
  const toasts = ref([])
  const timers = new Map()

  function openCart() {
    cartOpen.value = true
  }

  function closeCart() {
    cartOpen.value = false
  }

  /**
   * 轻量 Toast 队列。每个提示自动消失，也可以手动关闭。
   */
  function notify(message, type = 'success') {
    const id = ++seed
    toasts.value.push({ id, message, type })
    const timer = window.setTimeout(() => dismiss(id), 2800)
    timers.set(id, timer)
  }

  function dismiss(id) {
    toasts.value = toasts.value.filter((toast) => toast.id !== id)
    const timer = timers.get(id)
    if (timer) window.clearTimeout(timer)
    timers.delete(id)
  }

  return { cartOpen, toasts, openCart, closeCart, notify, dismiss }
})
