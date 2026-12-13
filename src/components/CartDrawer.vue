<script setup>
import { computed, onMounted, onUnmounted } from 'vue'
import { storeToRefs } from 'pinia'
import BaseIcon from './BaseIcon.vue'
import EmptyState from './EmptyState.vue'
import CartLineItem from './CartLineItem.vue'
import { useCartStore } from '@/stores/cart'
import { useUiStore } from '@/stores/ui'
import { useScrollLock } from '@/composables/useLocalStorage'
import { formatPrice } from '@/utils/format'

const cart = useCartStore()
const ui = useUiStore()
const { items, count, subtotal, isEmpty } = storeToRefs(cart)

const open = computed(() => ui.cartOpen)
useScrollLock(open)

const freeShippingGap = computed(() => Math.max(0, 99 - subtotal.value))
const progress = computed(() => Math.min(100, (subtotal.value / 99) * 100))

function updateQty(id, qty) {
  cart.updateQty(id, qty)
}

function removeItem(id) {
  cart.removeItem(id)
  ui.notify('已从购物车移除', 'error')
}

function onKeydown(event) {
  if (event.key === 'Escape' && ui.cartOpen) ui.closeCart()
}

onMounted(() => window.addEventListener('keydown', onKeydown))
onUnmounted(() => window.removeEventListener('keydown', onKeydown))
</script>

<template>
  <Teleport to="body">
    <Transition name="drawer">
      <div v-if="open" class="drawer" @click.self="ui.closeCart()">
        <aside class="drawer__panel" role="dialog" aria-modal="true" aria-label="购物车">
          <header class="drawer__head">
            <div>
              <p class="eyebrow eyebrow--plain">YOUR CART</p>
              <h2 class="drawer__title display">购物车 <sup>{{ count }}</sup></h2>
            </div>
            <button class="icon-btn" type="button" aria-label="关闭购物车" @click="ui.closeCart()">
              <BaseIcon name="close" :size="17" />
            </button>
          </header>

          <div v-if="!isEmpty" class="drawer__shipping">
            <p v-if="freeShippingGap > 0">
              再选 <strong>{{ formatPrice(freeShippingGap) }}</strong> 即可免配送费
            </p>
            <p v-else><strong>已享免配送费</strong>，慢慢喝。</p>
            <span class="drawer__bar"><i :style="{ width: `${progress}%` }"></i></span>
          </div>

          <div class="drawer__body">
            <EmptyState
              v-if="isEmpty"
              icon="cart"
              title="购物车还是空的"
              description="去菜单挑一杯今天的咖啡吧。"
              action-text="去点单"
              @action="ui.closeCart(); $router.push('/menu')"
            />
            <TransitionGroup v-else name="line" tag="div" class="drawer__lines">
              <CartLineItem
                v-for="item in items"
                :key="item.id"
                :item="item"
                compact
                @update-qty="updateQty"
                @remove="removeItem"
                @navigate="ui.closeCart()"
              />
            </TransitionGroup>
          </div>

          <footer v-if="!isEmpty" class="drawer__foot">
            <div class="drawer__total">
              <span>商品小计</span>
              <strong>{{ formatPrice(subtotal) }}</strong>
            </div>
            <p class="drawer__hint">配送费与优惠将在结算页计算</p>
            <RouterLink to="/cart" class="btn btn--block" @click="ui.closeCart()">
              去结算
              <BaseIcon name="arrow-right" :size="15" />
            </RouterLink>
            <button class="drawer__continue" type="button" @click="ui.closeCart()">继续逛逛</button>
          </footer>
        </aside>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.drawer {
  position: fixed;
  inset: 0;
  z-index: 95;
  display: flex;
  justify-content: flex-end;
  background: rgba(21, 36, 27, 0.45);
  backdrop-filter: blur(5px);
}

.drawer__panel {
  display: flex;
  flex-direction: column;
  width: min(460px, 100%);
  height: 100%;
  background: var(--paper-soft);
  box-shadow: -30px 0 70px rgba(15, 25, 18, 0.2);
}

.drawer__head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 18px;
  padding: 26px 24px 20px;
  border-bottom: 1px solid var(--line);
}

.drawer__title {
  margin-top: 8px;
  font-size: 32px;
}

.drawer__title sup {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 11px;
  letter-spacing: 0;
  vertical-align: super;
}

.drawer__shipping {
  padding: 13px 24px;
  color: var(--muted);
  background: rgba(216, 203, 184, 0.22);
  font-size: 9px;
}

.drawer__shipping strong {
  color: var(--clay);
  font-weight: 600;
}

.drawer__bar {
  display: block;
  height: 2px;
  margin-top: 8px;
  overflow: hidden;
  background: rgba(28, 36, 29, 0.1);
}

.drawer__bar i {
  display: block;
  height: 100%;
  background: var(--clay);
  transition: width 0.5s var(--ease);
}

.drawer__body {
  flex: 1;
  overflow-y: auto;
  padding: 4px 24px;
}

.drawer__lines {
  display: grid;
}

.drawer__foot {
  padding: 20px 24px 24px;
  border-top: 1px solid var(--line);
  background: var(--paper-soft);
}

.drawer__total {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 20px;
}

.drawer__total span {
  color: var(--muted);
  font-size: 11px;
}

.drawer__total strong {
  font-family: var(--font-display);
  font-size: 30px;
  font-weight: 400;
}

.drawer__hint {
  margin: 3px 0 13px;
  color: var(--muted);
  font-size: 9px;
}

.drawer__continue {
  display: block;
  width: 100%;
  margin-top: 10px;
  color: var(--muted);
  font-size: 10px;
  text-align: center;
  text-decoration: underline;
  text-underline-offset: 4px;
}

.drawer__continue:hover {
  color: var(--clay);
}

.drawer-enter-active,
.drawer-leave-active {
  transition: opacity 0.35s ease;
}

.drawer-enter-active .drawer__panel,
.drawer-leave-active .drawer__panel {
  transition: transform 0.45s var(--ease);
}

.drawer-enter-from,
.drawer-leave-to {
  opacity: 0;
}

.drawer-enter-from .drawer__panel,
.drawer-leave-to .drawer__panel {
  transform: translateX(100%);
}

.line-enter-active,
.line-leave-active {
  transition:
    opacity 0.3s ease,
    transform 0.3s ease;
}

.line-enter-from,
.line-leave-to {
  opacity: 0;
  transform: translateX(20px);
}

@media (max-width: 520px) {
  .drawer__panel {
    width: 100%;
  }
}
</style>
