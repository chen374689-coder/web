import { computed } from 'vue'
import { defineStore } from 'pinia'
import { useLocalStorage } from '@/composables/useLocalStorage'

/**
 * 购物车是全局状态，所以放进 Pinia。
 * items 同时通过组合式函数同步到 localStorage，刷新不会丢。
 */
export const useCartStore = defineStore('cart', () => {
  const items = useLocalStorage('sanwild-cart-v1', [])

  const count = computed(() => items.value.reduce((sum, item) => sum + item.qty, 0))
  const subtotal = computed(() =>
    items.value.reduce((sum, item) => sum + item.unitPrice * item.qty, 0),
  )
  const isEmpty = computed(() => items.value.length === 0)

  function addItem({ product, options = [], unitPrice, qty = 1 }) {
    const signature = [
      product.id,
      ...options.map((option) => `${option.key}:${option.value}`),
    ].join('|')

    const existing = items.value.find((item) => item.id === signature)
    if (existing) {
      existing.qty = Math.min(99, existing.qty + qty)
      return
    }

    items.value.push({
      id: signature,
      productId: product.id,
      name: product.name,
      en: product.en,
      image: product.image,
      basePrice: product.price,
      unitPrice,
      qty,
      options,
    })
  }

  function updateQty(id, nextQty) {
    const item = items.value.find((entry) => entry.id === id)
    if (!item) return
    item.qty = Math.max(1, Math.min(99, Number(nextQty) || 1))
  }

  function removeItem(id) {
    items.value = items.value.filter((item) => item.id !== id)
  }

  function clearCart() {
    items.value = []
  }

  return { items, count, subtotal, isEmpty, addItem, updateQty, removeItem, clearCart }
})
