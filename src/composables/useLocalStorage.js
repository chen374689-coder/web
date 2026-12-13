import { onUnmounted, ref, watch } from 'vue'

/**
 * 把响应式数据同步到 localStorage 的组合式函数。
 * 这里用 deep watch 监听嵌套变化，页面刷新后购物车仍然存在。
 */
export function useLocalStorage(key, fallback, { deep = true } = {}) {
  const state = ref(read())

  function read() {
    try {
      const raw = localStorage.getItem(key)
      return raw ? JSON.parse(raw) : fallback
    } catch {
      return fallback
    }
  }

  watch(
    state,
    (value) => {
      try {
        localStorage.setItem(key, JSON.stringify(value))
      } catch {
        // 隐私模式下 localStorage 可能不可用，静默降级即可。
      }
    },
    { deep },
  )

  return state
}

/**
 * 门店营业状态需要随时间变化，组件卸载时清理定时器。
 */
export function useNow(interval = 30_000) {
  const now = ref(new Date())
  const timer = window.setInterval(() => {
    now.value = new Date()
  }, interval)

  onUnmounted(() => window.clearInterval(timer))
  return now
}

/**
 * 弹窗打开时锁定页面滚动；关闭或卸载时恢复。
 */
export function useScrollLock(lockedRef) {
  watch(
    lockedRef,
    (locked) => {
      document.documentElement.classList.toggle('no-scroll', Boolean(locked))
    },
    { immediate: true },
  )

  onUnmounted(() => {
    document.documentElement.classList.remove('no-scroll')
  })
}
