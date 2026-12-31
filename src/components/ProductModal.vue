<script setup>
import { computed, reactive, ref, watch } from 'vue'
import BaseModal from './BaseModal.vue'
import BaseIcon from './BaseIcon.vue'
import QuantityStepper from './QuantityStepper.vue'
import PairingRecommendations from './PairingRecommendations.vue'
import { useCartStore } from '@/stores/cart'
import { useUiStore } from '@/stores/ui'
import { formatPrice } from '@/utils/format'
import { trackEvent } from '@/utils/tracker'

const props = defineProps({
  product: { type: Object, default: null },
  open: { type: Boolean, default: false },
})

const emit = defineEmits(['close'])
const cart = useCartStore()
const ui = useUiStore()

const selected = reactive({})
const qty = ref(1)

watch(
  () => [props.product, props.open],
  ([product, open]) => {
    if (!product || !open) return
    qty.value = 1
    Object.keys(selected).forEach((key) => delete selected[key])
    product.options.forEach((group) => {
      selected[group.key] = group.multiple ? [] : group.choices[0].id
    })
    trackEvent('product_view', {
      page: '/menu',
      productId: product.id,
      meta: { name: product.name, category: product.category },
    })
  },
  { immediate: true },
)

const selectedOptions = computed(() => {
  if (!props.product) return []
  const result = []
  for (const group of props.product.options) {
    const value = selected[group.key]
    const ids = group.multiple ? value || [] : [value]
    for (const id of ids) {
      const choice = group.choices.find((item) => item.id === id)
      if (!choice) continue
      result.push({
        key: group.key,
        groupLabel: group.label,
        value: choice.id,
        valueLabel: choice.label,
        delta: choice.delta,
      })
    }
  }
  return result
})

const unitPrice = computed(() => {
  if (!props.product) return 0
  return props.product.price + selectedOptions.value.reduce((sum, item) => sum + item.delta, 0)
})

const totalPrice = computed(() => unitPrice.value * qty.value)

function toggleChoice(group, choice) {
  if (group.multiple) {
    const list = selected[group.key] || []
    selected[group.key] = list.includes(choice.id)
      ? list.filter((id) => id !== choice.id)
      : [...list, choice.id]
  } else {
    selected[group.key] = choice.id
  }
}

function addToCart() {
  if (!props.product) return
  cart.addItem({
    product: props.product,
    options: selectedOptions.value,
    unitPrice: unitPrice.value,
    qty: qty.value,
  })
  trackEvent('add_to_cart', {
    page: '/menu',
    productId: props.product.id,
    meta: {
      qty: qty.value,
      unitPrice: unitPrice.value,
      options: selectedOptions.value.map((item) => `${item.key}:${item.value}`),
    },
  })
  ui.notify(`已加入购物车：${props.product.name} × ${qty.value}`)
  emit('close')
  window.setTimeout(() => ui.openCart(), 200)
}
</script>

<template>
  <BaseModal :open="open" size="wide" :title="product?.name" @close="emit('close')">
    <div v-if="product" class="detail">
      <div class="detail__media">
        <img :src="product.image" :alt="product.alt" />
        <div class="detail__media-caption">
          <span>{{ product.en }}</span>
          <span>{{ product.roast }} · {{ product.caffeine }}咖啡因</span>
        </div>
      </div>

      <div class="detail__content">
        <div class="detail__head">
          <span class="eyebrow eyebrow--plain">{{ product.badge || 'SINGLE CUP' }} / 定制</span>
          <h2 class="detail__title display">{{ product.name }}</h2>
          <p class="detail__en">{{ product.en }}</p>
          <p class="detail__desc">{{ product.detail }}</p>
          <div class="detail__notes">
            <span v-for="note in product.flavor" :key="note">{{ note }}</span>
          </div>
        </div>

        <div v-if="product.options.length" class="detail__options">
          <fieldset v-for="group in product.options" :key="group.key" class="option">
            <legend class="option__label">
              <span>{{ group.label }}</span>
              <small v-if="group.multiple">可多选</small>
              <small v-else>单选</small>
            </legend>
            <div class="option__choices">
              <button
                v-for="choice in group.choices"
                :key="choice.id"
                type="button"
                class="option__choice"
                :class="{
                  'option__choice--active': group.multiple
                    ? selected[group.key]?.includes(choice.id)
                    : selected[group.key] === choice.id,
                }"
                :aria-pressed="
                  group.multiple ? selected[group.key]?.includes(choice.id) : selected[group.key] === choice.id
                "
                @click="toggleChoice(group, choice)"
              >
                <span>{{ choice.label }}</span>
                <small v-if="choice.note">{{ choice.note }}</small>
                <em v-if="choice.delta">+{{ choice.delta }}</em>
              </button>
            </div>
          </fieldset>
        </div>

        <div v-else class="detail__simple">
          <p>这款点心每日限量，建议搭配一杯黑咖。</p>
        </div>

        <PairingRecommendations :product-ids="[product.id]" :limit="2" compact />

        <div class="detail__footer">
          <div class="detail__qty">
            <span>数量</span>
            <QuantityStepper v-model="qty" :max="20" />
          </div>
          <div class="detail__total">
            <span class="detail__total-label">合计</span>
            <strong>{{ formatPrice(totalPrice) }}</strong>
            <small v-if="selectedOptions.length">{{ formatPrice(unitPrice) }} / 份</small>
          </div>
          <button class="btn btn--clay detail__add" type="button" @click="addToCart">
            加入购物车
            <BaseIcon name="arrow-right" :size="15" />
          </button>
        </div>
      </div>
    </div>
  </BaseModal>
</template>

<style scoped>
.detail {
  display: grid;
  grid-template-columns: 0.92fr 1.08fr;
  min-height: 620px;
}

.detail__media {
  position: relative;
  min-height: 100%;
  overflow: hidden;
}

.detail__media::after {
  content: "";
  position: absolute;
  inset: 0;
  background: linear-gradient(to top, rgba(21, 36, 27, 0.55), transparent 38%);
}

.detail__media img {
  width: 100%;
  height: 100%;
  min-height: 620px;
}

.detail__media-caption {
  position: absolute;
  right: 22px;
  bottom: 22px;
  left: 22px;
  z-index: 1;
  display: flex;
  justify-content: space-between;
  gap: 16px;
  color: rgba(243, 238, 228, 0.8);
  font-family: var(--font-display);
  font-size: 8px;
  letter-spacing: 0.12em;
}

.detail__content {
  display: flex;
  flex-direction: column;
  padding: 48px 42px 32px;
}

.detail__head {
  padding-bottom: 24px;
  border-bottom: 1px solid var(--line);
}

.detail__title {
  margin-top: 14px;
  font-size: clamp(38px, 4vw, 56px);
  line-height: 1.04;
}

.detail__en {
  margin-top: 6px;
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 10px;
  letter-spacing: 0.18em;
}

.detail__desc {
  margin-top: 18px;
  color: var(--muted);
  font-size: 12px;
  line-height: 1.85;
}

.detail__notes {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
  margin-top: 16px;
}

.detail__notes span {
  padding: 4px 9px;
  border: 1px solid var(--line);
  border-radius: 999px;
  color: var(--ink-soft);
  font-size: 9px;
}

.detail__options {
  display: grid;
  gap: 20px;
  padding: 24px 0;
}

.option {
  min-width: 0;
  margin: 0;
  padding: 0;
  border: 0;
}

.option__label {
  display: flex;
  align-items: baseline;
  gap: 9px;
  margin-bottom: 10px;
  padding: 0;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.06em;
}

.option__label small {
  color: var(--muted);
  font-size: 9px;
  font-weight: 400;
}

.option__choices {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.option__choice {
  display: inline-flex;
  align-items: baseline;
  gap: 7px;
  min-height: 40px;
  padding: 8px 13px;
  border: 1px solid var(--line);
  border-radius: 3px;
  color: var(--ink-soft);
  background: transparent;
  font-size: 11px;
  transition:
    border-color 0.25s ease,
    background 0.25s ease,
    color 0.25s ease;
}

.option__choice small {
  color: var(--muted);
  font-size: 8px;
}

.option__choice em {
  color: var(--clay);
  font-size: 9px;
  font-style: normal;
}

.option__choice:hover {
  border-color: var(--line-strong);
}

.option__choice--active {
  border-color: var(--forest);
  color: var(--paper-soft);
  background: var(--forest);
}

.option__choice--active small,
.option__choice--active em {
  color: rgba(243, 238, 228, 0.7);
}

.detail__simple {
  padding: 30px 0;
  color: var(--muted);
  font-size: 12px;
}

.detail__footer {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 16px;
  margin-top: auto;
  padding-top: 22px;
  border-top: 1px solid var(--line);
}

.detail__qty {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 10px;
  color: var(--muted);
}

.detail__total {
  display: grid;
  margin-left: auto;
  text-align: right;
}

.detail__total-label {
  color: var(--muted);
  font-size: 9px;
}

.detail__total strong {
  font-family: var(--font-display);
  font-size: 25px;
  font-weight: 400;
  line-height: 1.1;
}

.detail__total small {
  color: var(--muted);
  font-size: 8px;
}

.detail__add {
  width: 100%;
}

@media (min-width: 721px) {
  .detail__add {
    width: auto;
    margin-left: 10px;
  }
}

@media (max-width: 820px) {
  .detail {
    grid-template-columns: 1fr;
  }

  .detail__media,
  .detail__media img {
    min-height: 260px;
    max-height: 320px;
  }

  .detail__content {
    padding: 30px 24px 24px;
  }
}

@media (max-width: 520px) {
  .detail__footer {
    gap: 14px;
  }

  .detail__qty {
    width: 100%;
    justify-content: space-between;
  }

  .detail__total {
    margin-left: 0;
    text-align: left;
  }

  .detail__add {
    flex: 1;
  }
}
</style>
