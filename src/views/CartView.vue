<script setup>
import { computed, reactive, ref } from 'vue'
import { storeToRefs } from 'pinia'
import { stores } from '@/data/stores'
import { createOrder } from '@/api'
import { useCartStore } from '@/stores/cart'
import { useUiStore } from '@/stores/ui'
import { formatPrice, pickupSlots, todayISO } from '@/utils/format'
import PageHero from '@/components/PageHero.vue'
import CartLineItem from '@/components/CartLineItem.vue'
import EmptyState from '@/components/EmptyState.vue'
import OrderSummary from '@/components/OrderSummary.vue'
import BaseIcon from '@/components/BaseIcon.vue'
import PairingRecommendations from '@/components/PairingRecommendations.vue'
import { getSessionId, trackEvent } from '@/utils/tracker'

const cart = useCartStore()
const ui = useUiStore()
const { items, count, subtotal, isEmpty } = storeToRefs(cart)

const step = ref(1)
const appliedCoupon = ref('')
const couponError = ref('')
const lastOrder = ref(null)
const submitting = ref(false)

const form = reactive({
  storeId: stores[0].id,
  time: pickupSlots()[0],
  name: '',
  phone: '',
  note: '',
  payment: 'wechat',
})
const errors = reactive({})
const touched = reactive({})

const discount = computed(() => (appliedCoupon.value ? Math.min(30, Math.round(subtotal.value * 0.1)) : 0))
const total = computed(() => Math.max(0, subtotal.value - discount.value))
const selectedStore = computed(() => stores.find((store) => store.id === form.storeId))
const timeSlots = pickupSlots()

const steps = [
  { index: 1, label: '购物车', en: 'CART' },
  { index: 2, label: '取餐信息', en: 'PICKUP' },
  { index: 3, label: '完成', en: 'DONE' },
]

function updateQty(id, qty) {
  cart.updateQty(id, qty)
}

function removeItem(id) {
  cart.removeItem(id)
  ui.notify('已从购物车移除')
}

function applyCoupon(code) {
  if (!code) {
    couponError.value = '请输入优惠码'
    return
  }
  if (code === 'SANWILD10') {
    appliedCoupon.value = code
    couponError.value = ''
    ui.notify('优惠码已使用：立减 10%')
  } else {
    couponError.value = '优惠码无效，试试 SANWILD10'
    appliedCoupon.value = ''
  }
}

function validateField(key) {
  const rules = {
    name: () => (form.name.trim().length >= 2 ? '' : '请填写至少 2 个字的称呼'),
    phone: () => (/^1[3-9]\d{9}$/.test(form.phone) ? '' : '请填写 11 位手机号'),
    storeId: () => (form.storeId ? '' : '请选择取餐门店'),
    time: () => (form.time ? '' : '请选择取餐时间'),
  }
  errors[key] = rules[key]?.() || ''
  return !errors[key]
}

function touch(key) {
  touched[key] = true
  validateField(key)
}

function validatePickup() {
  Object.keys({ name: '', phone: '', storeId: '', time: '' }).forEach((key) => {
    touched[key] = true
    validateField(key)
  })
  return !errors.name && !errors.phone && !errors.storeId && !errors.time
}

async function nextStep() {
  if (step.value === 1) {
    if (isEmpty.value) return
    trackEvent('checkout_start', {
      page: '/cart',
      meta: { itemCount: count.value, subtotal: subtotal.value },
    })
    step.value = 2
    window.scrollTo({ top: 0, behavior: 'smooth' })
    return
  }

  if (!validatePickup()) {
    ui.notify('取餐信息还不完整，请检查一下', 'error')
    return
  }

  await placeOrder()
}

async function placeOrder() {
  if (submitting.value) return
  const snapshot = items.value.map((item) => ({ ...item }))
  const localOrder = {
    items: snapshot,
    count: count.value,
    subtotal: subtotal.value,
    discount: discount.value,
    total: total.value,
    store: selectedStore.value,
    time: form.time,
    name: form.name,
    phone: form.phone,
    note: form.note,
    payment: form.payment === 'wechat' ? '微信支付' : '支付宝',
    date: todayISO().replaceAll('-', '.'),
  }

  submitting.value = true
  try {
    // 实际金额由后端根据商品和选项重新计算，前端只提交商品、数量和选项。
    const order = await createOrder({
      items: snapshot.map((item) => ({
        productId: item.productId,
        qty: item.qty,
        options: item.options,
      })),
      customer: { name: form.name, phone: form.phone },
      storeId: form.storeId,
      time: form.time,
      note: form.note,
      coupon: appliedCoupon.value,
      payment: localOrder.payment,
      sessionId: getSessionId(),
    })

    lastOrder.value = {
      ...localOrder,
      number: order.orderNo,
      subtotal: order.subtotal,
      discount: order.discount,
      total: order.total,
    }
    cart.clearCart()
    appliedCoupon.value = ''
    step.value = 3
    window.scrollTo({ top: 0, behavior: 'smooth' })
    ui.notify('下单成功，订单已保存到后端')
  } catch (error) {
    ui.notify(error.message || '下单失败，请确认后端服务已启动', 'error')
  } finally {
    submitting.value = false
  }
}

function goBack() {
  if (step.value === 2) step.value = 1
}

function startOver() {
  lastOrder.value = null
  step.value = 1
  form.name = ''
  form.phone = ''
  form.note = ''
}
</script>

<template>
  <div class="cart-page">
    <PageHero
      index="05"
      eyebrow="CHECKOUT / 结算"
      title="购物车"
      en="CART"
      intro="确认你点的咖啡，选好取餐门店与时间。每一杯都在你到店前现做。"
    >
      <template #aside>
        <div class="hero-cart-note">
          <span>PICKUP ONLY</span>
          <strong>约 10–15 分钟</strong>
          <p>目前仅支持到店自取。<br />请按预约时间到吧台报手机号。</p>
        </div>
      </template>
    </PageHero>

    <section class="section cart-body">
      <div class="container">
        <ol class="steps" aria-label="结算步骤">
          <li
            v-for="item in steps"
            :key="item.index"
            class="step"
            :class="{
              'step--active': step === item.index,
              'step--done': step > item.index,
            }"
          >
            <button
              type="button"
              :disabled="item.index >= step || step === 3"
              @click="step = item.index"
            >
              <span class="step__num">
                <BaseIcon v-if="step > item.index" name="check" :size="11" />
                <template v-else>0{{ item.index }}</template>
              </span>
              <span class="step__label">
                {{ item.label }}
                <small>{{ item.en }}</small>
              </span>
            </button>
            <i v-if="item.index < steps.length" class="step__line"></i>
          </li>
        </ol>

        <div v-if="step === 3 && lastOrder" class="order-success">
          <div class="order-ticket">
            <div class="order-ticket__top">
              <span class="order-success__check"><BaseIcon name="check" :size="26" /></span>
              <p class="eyebrow eyebrow--plain">ORDER CONFIRMED</p>
              <h2 class="display">好咖啡，<br />正在为你准备。</h2>
              <p class="order-ticket__thanks">谢谢你选择山野。到店后请向吧台出示取餐码。</p>
              <div class="order-ticket__code">
                <span>取餐码</span>
                <strong class="display-en">{{ lastOrder.number.slice(-4).toUpperCase() }}</strong>
              </div>
            </div>

            <div class="order-ticket__body">
              <div class="order-ticket__row">
                <span>订单编号</span>
                <strong>{{ lastOrder.number }}</strong>
              </div>
              <div class="order-ticket__row">
                <span>取餐门店</span>
                <strong>{{ lastOrder.store.city }} · {{ lastOrder.store.name }}</strong>
              </div>
              <div class="order-ticket__row">
                <span>取餐时间</span>
                <strong>{{ lastOrder.date }} · {{ lastOrder.time }}</strong>
              </div>
              <div class="order-ticket__row">
                <span>支付方式</span>
                <strong>{{ lastOrder.payment }}（模拟）</strong>
              </div>
              <div class="order-ticket__items">
                <div v-for="item in lastOrder.items" :key="item.id">
                  <span>{{ item.name }} × {{ item.qty }}</span>
                  <strong>{{ formatPrice(item.unitPrice * item.qty) }}</strong>
                </div>
              </div>
              <div class="order-ticket__total">
                <span>实付</span>
                <strong>{{ formatPrice(lastOrder.total) }}</strong>
              </div>
            </div>

            <div class="order-ticket__actions">
              <RouterLink to="/menu" class="btn">
                再点一杯
                <BaseIcon name="arrow-right" :size="15" />
              </RouterLink>
              <button class="btn btn--outline" type="button" @click="startOver">返回购物车</button>
            </div>
          </div>

          <div class="order-success__aside">
            <span class="order-success__seal">山野<br />咖啡</span>
            <p>咖啡会在你到店前 5 分钟开始制作，<br />如果会晚到，请提前致电门店。</p>
            <a :href="`tel:${lastOrder.store.phone.replaceAll(' ', '')}`" class="text-link">
              {{ lastOrder.store.phone }}
              <BaseIcon name="phone" :size="13" />
            </a>
          </div>
        </div>

        <div v-else class="cart-layout">
          <div class="cart-main">
            <EmptyState
              v-if="step === 1 && isEmpty"
              icon="cart"
              title="购物车还是空的"
              description="先挑一杯喜欢的咖啡吧。秋天的话，我们推荐桂花燕麦拿铁。"
              action-text="去菜单逛逛"
              @action="$router.push('/menu')"
            />

            <template v-else>
              <Transition name="step" mode="out-in">
                <section v-if="step === 1" key="cart" class="cart-step">
                  <header class="cart-step__head">
                    <div>
                      <p class="eyebrow eyebrow--plain">YOUR SELECTION</p>
                      <h2 class="cart-step__title display">已选 {{ count }} 件</h2>
                    </div>
                    <RouterLink to="/menu" class="text-link">
                      继续点单
                      <BaseIcon name="arrow-right" :size="13" />
                    </RouterLink>
                  </header>

                  <TransitionGroup name="line" tag="div" class="cart-lines">
                    <CartLineItem
                      v-for="item in items"
                      :key="item.id"
                      :item="item"
                      @update-qty="updateQty"
                      @remove="removeItem"
                    />
                  </TransitionGroup>

                  <PairingRecommendations
                    :product-ids="items.map((i) => i.productId)"
                    :limit="3"
                    title="买过这些的人常搭配 · 黄金搭档推荐"
                  />

                  <div class="cart-step__foot">
                    <p><BaseIcon name="leaf" :size="12" /> 自带杯到店可减 ¥3，请在备注中告诉我们。</p>
                    <button class="btn" type="button" @click="nextStep">
                      填写取餐信息
                      <BaseIcon name="arrow-right" :size="15" />
                    </button>
                  </div>
                </section>

                <section v-else key="pickup" class="cart-step">
                  <header class="cart-step__head">
                    <div>
                      <p class="eyebrow eyebrow--plain">PICKUP DETAILS</p>
                      <h2 class="cart-step__title display">怎么取这杯咖啡？</h2>
                    </div>
                    <button type="button" class="text-link cart-step__back" @click="goBack">
                      <BaseIcon name="arrow-left" :size="13" />
                      返回购物车
                    </button>
                  </header>

                  <form class="pickup-form" novalidate @submit.prevent="nextStep">
                    <div class="pickup-form__section">
                      <span class="pickup-form__legend"><i>01</i> 选择门店</span>
                      <div class="store-picks">
                        <button
                          v-for="store in stores"
                          :key="store.id"
                          type="button"
                          class="store-pick"
                          :class="{ 'store-pick--active': form.storeId === store.id }"
                          @click="form.storeId = store.id; touch('storeId')"
                        >
                          <span class="store-pick__city">{{ store.city }}</span>
                          <strong>{{ store.name }}</strong>
                          <small>{{ store.address }}</small>
                          <em>{{ store.hours }}</em>
                          <span class="store-pick__check">
                            <BaseIcon name="check" :size="11" />
                          </span>
                        </button>
                      </div>
                    </div>

                    <div class="pickup-form__section">
                      <span class="pickup-form__legend"><i>02</i> 取餐时间</span>
                      <div class="time-picks">
                        <button
                          v-for="slot in timeSlots"
                          :key="slot"
                          type="button"
                          class="time-pick"
                          :class="{ 'time-pick--active': form.time === slot }"
                          @click="form.time = slot; touch('time')"
                        >
                          {{ slot }}
                        </button>
                      </div>
                    </div>

                    <div class="pickup-form__section">
                      <span class="pickup-form__legend"><i>03</i> 取餐人</span>
                      <div class="pickup-form__grid">
                        <div class="field">
                          <label class="field__label" for="cart-name">称呼</label>
                          <input
                            id="cart-name"
                            v-model.trim="form.name"
                            class="input"
                            :class="{ 'input--error': touched.name && errors.name }"
                            type="text"
                            placeholder="怎么称呼你？"
                            autocomplete="name"
                            @blur="touch('name')"
                          />
                          <span v-if="touched.name && errors.name" class="error-text">{{ errors.name }}</span>
                        </div>
                        <div class="field">
                          <label class="field__label" for="cart-phone">手机号</label>
                          <input
                            id="cart-phone"
                            v-model.trim="form.phone"
                            class="input"
                            :class="{ 'input--error': touched.phone && errors.phone }"
                            type="tel"
                            inputmode="numeric"
                            placeholder="用于接收取餐提醒"
                            autocomplete="tel"
                            @blur="touch('phone')"
                          />
                          <span v-if="touched.phone && errors.phone" class="error-text">{{ errors.phone }}</span>
                        </div>
                      </div>
                      <div class="field pickup-form__note">
                        <label class="field__label" for="cart-note">
                          备注
                          <span class="field__hint">选填</span>
                        </label>
                        <textarea
                          id="cart-note"
                          v-model.lazy="form.note"
                          class="textarea"
                          placeholder="例如：自带杯、少冰、对坚果过敏……"
                        ></textarea>
                      </div>
                    </div>

                    <div class="pickup-form__section">
                      <span class="pickup-form__legend"><i>04</i> 支付方式</span>
                      <div class="pay-picks">
                        <button
                          type="button"
                          class="pay-pick"
                          :class="{ 'pay-pick--active': form.payment === 'wechat' }"
                          @click="form.payment = 'wechat'"
                        >
                          <span class="pay-pick__icon">微</span>
                          微信支付
                          <i></i>
                        </button>
                        <button
                          type="button"
                          class="pay-pick"
                          :class="{ 'pay-pick--active': form.payment === 'alipay' }"
                          @click="form.payment = 'alipay'"
                        >
                          <span class="pay-pick__icon pay-pick__icon--blue">支</span>
                          支付宝
                          <i></i>
                        </button>
                      </div>
                      <p class="pickup-form__tip">这是课程演示，不会产生真实扣款。</p>
                    </div>
                  </form>
                </section>
              </Transition>
            </template>
          </div>

          <OrderSummary
            v-if="!isEmpty"
            :item-count="count"
            :subtotal="subtotal"
            :discount="discount"
            :total="total"
            :applied-coupon="appliedCoupon"
            :coupon-error="couponError"
            :action-text="
              submitting
                ? '正在提交订单…'
                : step === 1
                  ? '填写取餐信息'
                  : `确认下单 · ${formatPrice(total)}`
            "
            :action-disabled="submitting"
            :note="step === 2 ? `取餐门店：${selectedStore.city} · ${selectedStore.name}` : '支持到店自取，不收取配送费。'"
            @apply-coupon="applyCoupon"
            @action="nextStep"
          >
            <div v-if="step === 2" class="summary-pickup">
              <span>PICKUP</span>
              <p>{{ form.time || '请选择时间' }} · {{ selectedStore.name }}</p>
            </div>
          </OrderSummary>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.hero-cart-note {
  width: 225px;
  padding-left: 18px;
  border-left: 1px solid var(--line-strong);
}

.hero-cart-note > span {
  color: var(--page-hero-accent, var(--clay));
  font-family: var(--font-display);
  font-size: 7px;
  letter-spacing: 0.12em;
}

.hero-cart-note strong {
  display: block;
  margin-top: 6px;
  font-family: var(--font-serif);
  font-size: 22px;
  font-weight: 400;
}

.hero-cart-note p {
  margin-top: 5px;
  color: var(--page-hero-text, var(--muted));
  font-size: 9px;
  line-height: 1.8;
}

.cart-body {
  background: var(--paper);
}

.steps {
  display: flex;
  align-items: center;
  max-width: 640px;
  margin-bottom: 40px;
}

.step {
  display: flex;
  align-items: center;
  flex: 1;
}

.step:last-child {
  flex: none;
}

.step button {
  display: flex;
  align-items: center;
  gap: 9px;
  color: var(--muted);
  text-align: left;
}

.step button:disabled {
  cursor: default;
}

.step__num {
  display: grid;
  place-items: center;
  width: 28px;
  height: 28px;
  flex: none;
  border: 1px solid var(--line);
  border-radius: 50%;
  font-family: var(--font-display);
  font-size: 8px;
  transition:
    color 0.3s ease,
    background 0.3s ease,
    border-color 0.3s ease;
}

.step__label {
  display: grid;
  gap: 1px;
  font-size: 10px;
  white-space: nowrap;
}

.step__label small {
  font-family: var(--font-display);
  font-size: 6px;
  letter-spacing: 0.1em;
  opacity: 0.6;
}

.step--active button {
  color: var(--ink);
}

.step--active .step__num {
  color: var(--paper);
  border-color: var(--forest);
  background: var(--forest);
}

.step--done button {
  color: var(--clay);
}

.step--done .step__num {
  color: var(--paper);
  border-color: var(--clay);
  background: var(--clay);
}

.step__line {
  height: 1px;
  flex: 1;
  margin: 0 12px;
  background: var(--line);
}

.cart-layout {
  display: grid;
  grid-template-columns: minmax(0, 1.42fr) minmax(300px, 0.58fr);
  align-items: start;
  gap: clamp(30px, 5vw, 70px);
}

.cart-main {
  min-width: 0;
}

.cart-step__head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
  padding-bottom: 19px;
  border-bottom: 1px solid var(--line);
}

.cart-step__title {
  margin-top: 7px;
  font-size: clamp(28px, 3.4vw, 38px);
}

.cart-step__back {
  flex: none;
}

.cart-lines {
  display: grid;
}

.cart-step__foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
  margin-top: 25px;
}

.cart-step__foot p {
  display: flex;
  align-items: center;
  gap: 7px;
  color: var(--muted);
  font-size: 9px;
}

.cart-step__foot svg {
  color: var(--clay);
}

.pickup-form {
  display: grid;
  gap: 0;
}

.pickup-form__section {
  padding: 21px 0;
  border-bottom: 1px solid var(--line);
}

.pickup-form__legend {
  display: flex;
  align-items: center;
  gap: 9px;
  margin-bottom: 14px;
  color: var(--ink-soft);
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.05em;
}

.pickup-form__legend i {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 8px;
  font-style: normal;
}

.store-picks {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
}

.store-pick {
  position: relative;
  display: grid;
  gap: 3px;
  padding: 13px;
  border: 1px solid var(--line);
  text-align: left;
  transition:
    border-color 0.25s ease,
    background 0.25s ease;
}

.store-pick:hover {
  border-color: var(--line-strong);
}

.store-pick--active {
  border-color: var(--forest);
  background: var(--paper-soft);
}

.store-pick__city {
  color: var(--muted);
  font-size: 8px;
}

.store-pick strong {
  font-family: var(--font-serif);
  font-size: 17px;
  font-weight: 400;
}

.store-pick small {
  color: var(--muted);
  font-size: 8px;
  line-height: 1.55;
}

.store-pick em {
  color: var(--muted);
  font-size: 7px;
  font-style: normal;
}

.store-pick__check {
  position: absolute;
  top: 10px;
  right: 10px;
  display: grid;
  place-items: center;
  width: 15px;
  height: 15px;
  border-radius: 50%;
  color: transparent;
  background: rgba(28, 36, 29, 0.07);
}

.store-pick--active .store-pick__check {
  color: var(--paper);
  background: var(--forest);
}

.time-picks {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}

.time-pick {
  min-height: 37px;
  padding: 0 13px;
  border: 1px solid var(--line);
  color: var(--muted);
  font-size: 9px;
  transition:
    color 0.25s ease,
    background 0.25s ease,
    border-color 0.25s ease;
}

.time-pick:hover {
  border-color: var(--line-strong);
}

.time-pick--active {
  color: var(--paper);
  border-color: var(--forest);
  background: var(--forest);
}

.pickup-form__grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
}

.pickup-form__note {
  margin-top: 14px;
}

.pickup-form__note .textarea {
  min-height: 78px;
}

.pay-picks {
  display: flex;
  gap: 8px;
}

.pay-pick {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  min-height: 43px;
  padding: 0 14px;
  border: 1px solid var(--line);
  color: var(--muted);
  font-size: 9px;
  transition:
    border-color 0.25s ease,
    color 0.25s ease,
    background 0.25s ease;
}

.pay-pick--active {
  color: var(--ink);
  border-color: var(--forest);
  background: var(--paper-soft);
}

.pay-pick__icon {
  display: grid;
  place-items: center;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  color: var(--paper);
  background: #5a9b5f;
  font-size: 9px;
}

.pay-pick__icon--blue {
  background: #4c82b8;
}

.pay-pick i {
  width: 8px;
  height: 8px;
  margin-left: 4px;
  border: 1px solid var(--line-strong);
  border-radius: 50%;
}

.pay-pick--active i {
  border: 2px solid var(--forest);
  background: var(--forest);
}

.pickup-form__tip {
  margin-top: 9px;
  color: var(--muted);
  font-size: 8px;
}

.summary-pickup {
  padding: 15px 0;
  border-bottom: 1px solid var(--line);
}

.summary-pickup span {
  color: var(--clay);
  font-family: var(--font-display);
  font-size: 6px;
  letter-spacing: 0.1em;
}

.summary-pickup p {
  margin-top: 4px;
  font-size: 10px;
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

.step-enter-active,
.step-leave-active {
  transition:
    opacity 0.3s ease,
    transform 0.35s var(--ease);
}

.step-enter-from {
  opacity: 0;
  transform: translateX(16px);
}

.step-leave-to {
  opacity: 0;
  transform: translateX(-16px);
}

/* 成功页 */
.order-success {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(220px, 0.38fr);
  gap: clamp(30px, 5vw, 70px);
  align-items: start;
}

.order-ticket {
  border: 1px solid var(--line);
  background: var(--paper-soft);
}

.order-ticket__top {
  position: relative;
  padding: 45px 40px 33px;
  border-bottom: 1px dashed var(--line-strong);
  background:
    radial-gradient(circle at 90% 15%, rgba(199, 161, 101, 0.16), transparent 24%),
    var(--forest);
  color: var(--paper);
}

.order-ticket__top::before,
.order-ticket__top::after {
  content: "";
  position: absolute;
  bottom: -8px;
  width: 15px;
  height: 15px;
  border-radius: 50%;
  background: var(--paper);
}

.order-ticket__top::before {
  left: -8px;
}

.order-ticket__top::after {
  right: -8px;
}

.order-success__check {
  display: grid;
  place-items: center;
  width: 52px;
  height: 52px;
  margin-bottom: 18px;
  border-radius: 50%;
  color: var(--forest);
  background: var(--gold);
}

.order-ticket__top h2 {
  margin-top: 13px;
  font-size: clamp(36px, 5vw, 58px);
  line-height: 1.18;
}

.order-ticket__thanks {
  max-width: 420px;
  margin-top: 14px;
  color: rgba(243, 238, 228, 0.55);
  font-size: 10px;
  line-height: 1.8;
}

.order-ticket__code {
  display: inline-flex;
  align-items: baseline;
  gap: 12px;
  margin-top: 22px;
  padding: 9px 15px;
  border: 1px solid rgba(243, 238, 228, 0.25);
}

.order-ticket__code span {
  color: rgba(243, 238, 228, 0.48);
  font-size: 8px;
}

.order-ticket__code strong {
  color: var(--gold);
  font-size: 27px;
  font-weight: 400;
  letter-spacing: 0.12em;
}

.order-ticket__body {
  padding: 25px 40px 28px;
}

.order-ticket__row {
  display: flex;
  justify-content: space-between;
  gap: 24px;
  padding: 7px 0;
  color: var(--muted);
  font-size: 9px;
}

.order-ticket__row strong {
  color: var(--ink);
  font-weight: 400;
  text-align: right;
}

.order-ticket__items {
  display: grid;
  gap: 6px;
  margin-top: 14px;
  padding: 14px 0;
  border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
  color: var(--muted);
  font-size: 9px;
}

.order-ticket__items div {
  display: flex;
  justify-content: space-between;
  gap: 20px;
}

.order-ticket__items strong {
  color: var(--ink-soft);
  font-weight: 400;
}

.order-ticket__total {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 20px;
  padding-top: 16px;
}

.order-ticket__total span {
  font-size: 10px;
  font-weight: 600;
}

.order-ticket__total strong {
  font-family: var(--font-display);
  font-size: 32px;
  font-weight: 400;
}

.order-ticket__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 9px;
  padding: 0 40px 32px;
}

.order-success__aside {
  display: grid;
  justify-items: start;
  gap: 20px;
  padding-top: 10px;
}

.order-success__seal {
  display: grid;
  place-items: center;
  width: 74px;
  height: 74px;
  border: 1px solid var(--clay);
  color: var(--clay);
  font-family: var(--font-serif);
  font-size: 16px;
  line-height: 1.4;
  text-align: center;
}

.order-success__aside p {
  color: var(--muted);
  font-size: 9px;
  line-height: 1.8;
}

@media (max-width: 980px) {
  .cart-layout,
  .order-success {
    grid-template-columns: 1fr;
  }

  .order-success__aside {
    display: none;
  }
}

@media (max-width: 700px) {
  .steps {
    margin-bottom: 28px;
  }

  .step__label {
    display: none;
  }

  .step__line {
    margin: 0 8px;
  }

  .store-picks {
    grid-template-columns: 1fr;
  }

  .pickup-form__grid {
    grid-template-columns: 1fr;
  }

  .cart-step__foot {
    align-items: flex-start;
    flex-direction: column;
    gap: 15px;
  }

  .cart-step__foot .btn {
    width: 100%;
  }

  .order-ticket__top,
  .order-ticket__body {
    padding-right: 22px;
    padding-left: 22px;
  }

  .order-ticket__actions {
    padding-right: 22px;
    padding-left: 22px;
  }

  .order-ticket__actions .btn {
    flex: 1;
  }
}
</style>
