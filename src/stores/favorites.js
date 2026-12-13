import { computed } from 'vue'
import { defineStore } from 'pinia'
import { useLocalStorage } from '@/composables/useLocalStorage'

export const useFavoriteStore = defineStore('favorites', () => {
  const ids = useLocalStorage('sanwild-favorite-beans-v1', [])
  const count = computed(() => ids.value.length)

  function has(id) {
    return ids.value.includes(id)
  }

  function toggle(id) {
    ids.value = has(id) ? ids.value.filter((item) => item !== id) : [...ids.value, id]
  }

  return { ids, count, has, toggle }
})
