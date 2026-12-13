<script setup>
import { ref } from 'vue'
import BaseIcon from './BaseIcon.vue'
import { formatPrice } from '@/utils/format'

const props = defineProps({
  itemCount: { type: Number, default: 0 },
  subtotal: { type: Number, default: 0 },
  discount: { type: Number, default: 0 },
  shipping: { type: Number, default: 0 },
  total: { type: Number, default: 0 },
  appliedCoupon: { type: String, default: '' },
  couponError: { type: String, default: '' },
  actionText: { type: String, default: '提交订单' },
  actionDisabled: { type: Boolean, default: false },
  showCoupon: { type: Boolean, default: true },
  note: { type: String, default: '' },
})

const emit = defineEmits(['apply-coupon', 'action'])
const code = ref('')

function apply() {
  emit('apply-coupon', code.value.trim().toUpperCase())
}
</script>

<template>
  <aside class="summary">
    <div class="summary__head">
      <div>
        <p class="eyebrow eyebrow--plain">ORDER SUMMARY</p>
        <h2 class="summary__title display">订单小计</h2>
      </div>
      <span class="summary__count">{{ itemCount }} 件</span>
    </div>

    <slot />

    <div v-if="showCoupon" class="summary__coupon">
      <div class="summary__coupon-row">
        <input
          v-model.trim="code"
          class="summary__coupon-input"
          type="text"
          placeholder="输入优惠码 SANWILD10"
          aria-label="优惠码"
          :disabled="Boolean(appliedCoupon)"
          @keydown.enter.prevent="apply"
        />
        <button type="button" :disabled="Boolean(appliedCoupon)" @click="apply">
          {{ appliedCoupon ? '已使用' : '使用' }}
        </button>
      </div>
      <p v-if="appliedCoupon" class="summary__coupon-ok">
        <BaseIcon name="check" :size="11" />
        {{ appliedCoupon }} · 已减 {{ formatPrice(discount) }}
      </p>
      <p v-if="couponError" class="summary__coupon-error">{{ couponError }}</p>
    </div>

    <dl class="summary__rows">
      <div>
        <dt>商品小计</dt>
        <dd>{{ formatPrice(subtotal) }}</dd>
      </div>
      <div v-if="discount">
        <dt>优惠</dt>
        <dd class="summary__discount">-{{ formatPrice(discount) }}</dd>
      </div>
      <div>
        <dt>配送费</dt>
        <dd>{{ shipping ? formatPrice(shipping) : '免配送费' }}</dd>
      </div>
    </dl>

    <div class="summary__total">
      <span>应付合计</span>
      <strong>{{ formatPrice(total) }}</strong>
    </div>

    <p v-if="note" class="summary__note">{{ note }}</p>

    <button
      class="btn btn--clay btn--block summary__action"
      type="button"
      :disabled="actionDisabled"
      @click="emit('action')"
    >
      {{ actionText }}
      <BaseIcon name="arrow-right" :size="15" />
    </button>

    <p class="summary__safe">
      <BaseIcon name="leaf" :size="12" />
      每一杯都现点现做，请预留 10–15 分钟
    </p>
  </aside>
</template>

<style scoped>
.summary {
  position: sticky;
  top: calc(var(--header-h) + 24px);
  padding: 27px;
  border: 1px solid var(--line);
  background: var(--paper-soft);
}

.summary__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  padding-bottom: 18px;
  border-bottom: 1px solid var(--line);
}

.summary__title {
  margin-top: 7px;
  font-size: 27px;
}

.summary__count {
  color: var(--muted);
  font-size: 9px;
}

.summary__coupon {
  padding: 17px 0;
  border-bottom: 1px solid var(--line);
}

.summary__coupon-row {
  display: flex;
  border-bottom: 1px solid var(--line-strong);
}

.summary__coupon-input {
  flex: 1;
  min-width: 0;
  height: 38px;
  border: 0;
  outline: 0;
  background: transparent;
  font-size: 10px;
  letter-spacing: 0.04em;
}

.summary__coupon-input::placeholder {
  color: #a7a495;
}

.summary__coupon-row button {
  padding: 0 5px;
  color: var(--clay);
  font-size: 10px;
  font-weight: 600;
}

.summary__coupon-row button:disabled {
  color: var(--muted);
  cursor: default;
}

.summary__coupon-ok {
  display: flex;
  align-items: center;
  gap: 5px;
  margin-top: 7px;
  color: var(--forest-soft);
  font-size: 9px;
}

.summary__coupon-error {
  margin-top: 7px;
  color: var(--clay);
  font-size: 9px;
}

.summary__rows {
  display: grid;
  gap: 8px;
  margin: 17px 0;
  color: var(--muted);
  font-size: 10px;
}

.summary__rows div {
  display: flex;
  justify-content: space-between;
  gap: 20px;
}

.summary__rows dd {
  margin: 0;
  color: var(--ink-soft);
}

.summary__discount {
  color: var(--clay) !important;
}

.summary__total {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 20px;
  padding-top: 16px;
  border-top: 1px solid var(--line-strong);
}

.summary__total span {
  font-size: 11px;
  font-weight: 600;
}

.summary__total strong {
  font-family: var(--font-display);
  font-size: 33px;
  font-weight: 400;
  line-height: 1;
}

.summary__note {
  margin-top: 12px;
  color: var(--muted);
  font-size: 9px;
  line-height: 1.7;
}

.summary__action {
  margin-top: 18px;
}

.summary__safe {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  margin-top: 12px;
  color: var(--muted);
  font-size: 8px;
  text-align: center;
}

@media (max-width: 980px) {
  .summary {
    position: static;
  }
}
</style>
