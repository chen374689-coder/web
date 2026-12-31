<script setup>
import { computed, ref, watch } from 'vue'
import BaseIcon from './BaseIcon.vue'
import { getRecommendations } from '@/api'
import { findProduct } from '@/data/products'
import { useCartStore } from '@/stores/cart'
import { useUiStore } from '@/stores/ui'
import { formatPrice } from '@/utils/format'
import { trackEvent } from '@/utils/tracker'

const props = defineProps({
  productIds: { type: Array, default: () => [] },
  limit: { type: Number, default: 3 },
  compact: { type: Boolean, default: false },
  title: { type: String, default: '黄金搭档 · 大数据关联推荐' },
})

const cart = useCartStore()
const ui = useUiStore()

const recommendations = ref([])
const loading = ref(false)
const recentlyAdded = ref({})

let requestSeq = 0

const normalizedKey = computed(() => {
  const ids = (props.productIds || [])
    .map((id) => String(id || '').trim())
    .filter(Boolean)
  const uniqueIds = [...new Set(ids)]
  return `${uniqueIds.join(',')}|${props.limit}`
})

watch(
  normalizedKey,
  async () => {
    const ids = (props.productIds || [])
      .map((id) => String(id || '').trim())
      .filter(Boolean)
    const uniqueIds = [...new Set(ids)]

    if (!uniqueIds.length) {
      recommendations.value = []
      loading.value = false
      return
    }

    const currentSeq = ++requestSeq
    loading.value = true
    try {
      const data = await getRecommendations(uniqueIds, props.limit)
      if (currentSeq !== requestSeq) return
      recommendations.value = Array.isArray(data) ? data : []
    } catch {
      if (currentSeq !== requestSeq) return
      recommendations.value = []
    } finally {
      if (currentSeq === requestSeq) {
        loading.value = false
      }
    }
  },
  { immediate: true },
)

function resolveImage(item) {
  return findProduct(item.id)?.image || item.image
}

function formatLift(lift) {
  const num = Number(lift)
  if (!Number.isFinite(num) || num <= 0) return '1.0'
  return num.toFixed(2).replace(/\.00$/, '').replace(/(\.\d)0$/, '$1')
}

function strategyBadge(item) {
  if (item.strategy === 'apriori' && item.confidence != null) {
    const pct = Math.round(Number(item.confidence) * 100)
    const liftText = formatLift(item.lift)
    return `Apriori 置信度 ${pct}% · Lift ${liftText}×`
  }
  return '高人气推荐'
}

function defaultReason(item) {
  if (item.reason) return item.reason
  if (item.sourceProductName) {
    return `点「${item.sourceProductName}」的顾客常同时搭配`
  }
  return '门店高人气风味搭档，闭眼入不踩雷'
}

function buildDefaultSelection(item) {
  const local = findProduct(item.id)
  const optionGroups = Array.isArray(item.options) && item.options.length
    ? item.options
    : local?.options || []

  const selectedOptions = []
  for (const group of optionGroups) {
    if (group.multiple || !Array.isArray(group.choices) || !group.choices.length) continue
    const choice = group.choices[0]
    selectedOptions.push({
      key: group.key,
      groupLabel: group.label,
      value: choice.id,
      valueLabel: choice.label,
      delta: Number(choice.delta || 0),
    })
  }

  const basePrice = Number(item.price ?? local?.price ?? 0)
  const unitPrice = basePrice + selectedOptions.reduce((sum, opt) => sum + opt.delta, 0)

  const productPayload = {
    ...(local || {}),
    ...item,
    price: basePrice,
    image: resolveImage(item),
    options: optionGroups,
  }

  return { product: productPayload, options: selectedOptions, unitPrice }
}

function quickAdd(item) {
  const { product, options, unitPrice } = buildDefaultSelection(item)
  cart.addItem({
    product,
    options,
    unitPrice,
    qty: 1,
  })
  ui.notify(`已一键加购：${product.name}`)
  trackEvent('rec_click', {
    productId: item.id,
    meta: {
      strategy: item.strategy || 'popular',
      confidence: item.confidence ?? null,
      lift: item.lift ?? null,
      sourceProductName: item.sourceProductName || '',
    },
  })

  recentlyAdded.value = { ...recentlyAdded.value, [item.id]: true }
  window.setTimeout(() => {
    const next = { ...recentlyAdded.value }
    delete next[item.id]
    recentlyAdded.value = next
  }, 1200)
}
</script>

<template>
  <section
    v-if="loading || recommendations.length"
    class="pairing"
    :class="{ 'pairing--compact': compact }"
    aria-label="黄金搭档关联推荐"
  >
    <header class="pairing__head">
      <div class="pairing__title-wrap">
        <span class="pairing__eyebrow">
          <BaseIcon name="spark" :size="11" />
          APRIORI PAIRING
        </span>
        <h3 class="pairing__title">{{ title }}</h3>
      </div>
      <span class="pairing__hint">实时数仓挖掘</span>
    </header>

    <div v-if="loading && !recommendations.length" class="pairing__skeleton">
      <div v-for="n in Math.min(limit, 3)" :key="n" class="pairing__skeleton-card">
        <span class="pairing__skeleton-thumb"></span>
        <div class="pairing__skeleton-lines">
          <i></i>
          <i class="is-short"></i>
        </div>
      </div>
    </div>

    <div v-else class="pairing__grid">
      <article
        v-for="item in recommendations"
        :key="item.id"
        class="pairing-card"
        :class="{ 'pairing-card--apriori': item.strategy === 'apriori' }"
      >
        <div class="pairing-card__thumb">
          <img :src="resolveImage(item)" :alt="item.name" loading="lazy" />
        </div>

        <div class="pairing-card__body">
          <div class="pairing-card__top">
            <h4 class="pairing-card__name">{{ item.name }}</h4>
            <strong class="pairing-card__price">{{ formatPrice(item.price) }}</strong>
          </div>

          <span
            class="pairing-card__badge"
            :class="{ 'pairing-card__badge--popular': item.strategy !== 'apriori' }"
          >
            {{ strategyBadge(item) }}
          </span>

          <p class="pairing-card__reason">{{ defaultReason(item) }}</p>

          <button
            type="button"
            class="pairing-card__btn"
            :class="{ 'is-added': recentlyAdded[item.id] }"
            @click="quickAdd(item)"
          >
            <BaseIcon :name="recentlyAdded[item.id] ? 'check' : 'plus'" :size="11" />
            <span>{{ recentlyAdded[item.id] ? '已加入购物车' : '一键加购' }}</span>
          </button>
        </div>
      </article>
    </div>
  </section>
</template>

<style scoped>
.pairing {
  margin-top: 26px;
  padding: 20px;
  border: 1px solid var(--line-strong);
  border-radius: 3px;
  background:
    radial-gradient(circle at 92% 8%, rgb(212 155 84 / 12%), transparent 42%),
    var(--paper-soft);
}

.pairing--compact {
  margin-top: 16px;
  margin-bottom: 18px;
  padding: 14px 16px;
}

.pairing__head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--line);
}

.pairing__eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  color: var(--gold);
  font-family: var(--font-display);
  font-size: 9px;
  letter-spacing: 0.16em;
}

.pairing__title {
  margin-top: 4px;
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 16px;
  font-weight: 500;
  line-height: 1.3;
}

.pairing--compact .pairing__title {
  font-size: 14px;
}

.pairing__hint {
  flex: none;
  padding: 3px 8px;
  border: 1px solid var(--line);
  border-radius: 999px;
  color: var(--muted);
  font-size: 9px;
  letter-spacing: 0.04em;
}

.pairing__grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 12px;
  margin-top: 14px;
}

.pairing--compact .pairing__grid {
  grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
  gap: 10px;
  margin-top: 12px;
}

.pairing-card {
  display: grid;
  grid-template-columns: 68px minmax(0, 1fr);
  gap: 12px;
  padding: 11px;
  border: 1px solid var(--line);
  border-radius: 3px;
  background: var(--paper);
  transition:
    border-color 0.25s ease,
    transform 0.25s ease,
    background 0.25s ease;
}

.pairing--compact .pairing-card {
  grid-template-columns: 56px minmax(0, 1fr);
  gap: 10px;
  padding: 9px;
}

.pairing-card:hover {
  border-color: var(--line-strong);
  transform: translateY(-1px);
}

.pairing-card__thumb {
  width: 68px;
  height: 68px;
  overflow: hidden;
  border: 1px solid var(--line);
  border-radius: 2px;
  background: var(--paper-deep, var(--paper-soft));
}

.pairing--compact .pairing-card__thumb {
  width: 56px;
  height: 56px;
}

.pairing-card__thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.pairing-card__body {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.pairing-card__top {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
}

.pairing-card__name {
  color: var(--ink);
  font-family: var(--font-serif);
  font-size: 13px;
  font-weight: 500;
  line-height: 1.3;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.pairing-card__price {
  flex: none;
  color: var(--gold);
  font-family: var(--font-display);
  font-size: 12px;
  font-weight: 600;
}

.pairing-card__badge {
  display: inline-flex;
  align-items: center;
  align-self: flex-start;
  max-width: 100%;
  margin-top: 5px;
  padding: 2px 7px;
  border: 1px solid var(--line-strong);
  border-radius: 999px;
  color: var(--gold);
  background: rgb(212 155 84 / 12%);
  font-size: 9px;
  line-height: 1.4;
  letter-spacing: 0.02em;
}

.pairing-card__badge--popular {
  border-color: var(--line);
  color: var(--muted);
  background: transparent;
}

.pairing-card__reason {
  margin-top: 6px;
  color: var(--muted);
  font-size: 10px;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.pairing-card__btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  align-self: flex-start;
  margin-top: 8px;
  padding: 5px 10px;
  border: 1px solid var(--line-strong);
  border-radius: 2px;
  color: var(--gold);
  background: transparent;
  font-size: 10px;
  font-weight: 500;
  letter-spacing: 0.04em;
  transition:
    color 0.2s ease,
    background 0.2s ease,
    border-color 0.2s ease;
}

.pairing-card__btn:hover,
.pairing-card__btn.is-added {
  color: var(--paper);
  border-color: var(--clay);
  background: var(--clay);
}

.pairing__skeleton {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 12px;
  margin-top: 14px;
}

.pairing__skeleton-card {
  display: grid;
  grid-template-columns: 56px 1fr;
  gap: 10px;
  padding: 10px;
  border: 1px solid var(--line);
  border-radius: 3px;
  background: var(--paper);
}

.pairing__skeleton-thumb {
  width: 56px;
  height: 56px;
  border-radius: 2px;
  background: var(--line);
}

.pairing__skeleton-lines {
  display: grid;
  gap: 8px;
  align-content: center;
}

.pairing__skeleton-lines i {
  display: block;
  height: 10px;
  border-radius: 2px;
  background: var(--line);
}

.pairing__skeleton-lines i.is-short {
  width: 62%;
}

@media (max-width: 640px) {
  .pairing {
    padding: 15px;
  }

  .pairing__grid {
    grid-template-columns: 1fr;
  }
}
</style>
